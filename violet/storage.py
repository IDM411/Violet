"""Durable task state and append-only application audit events."""
import json
import sqlite3
import uuid
import time
from contextlib import contextmanager
from datetime import datetime, timezone

TERMINAL = {"succeeded", "failed", "timed_out", "cancelled", "interrupted", "denied"}

def now():
    return datetime.now(timezone.utc).isoformat()

SCHEMA = """
            CREATE TABLE tasks (
              id TEXT PRIMARY KEY, workflow TEXT NOT NULL, payload TEXT NOT NULL,
              priority INTEGER NOT NULL, status TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
              retries INTEGER NOT NULL, timeout REAL NOT NULL, approved INTEGER NOT NULL DEFAULT 0,
              cancel_requested INTEGER NOT NULL DEFAULT 0, result TEXT, created TEXT NOT NULL
            );
            CREATE TABLE events (
              seq INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL REFERENCES tasks(id),
              at TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL
            );
            CREATE INDEX tasks_queue ON tasks(status, priority DESC, created);
            """
VERSION = 1


def schema_objects(db):
    rows = db.execute("SELECT name, sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'")
    return {name: " ".join(sql.split()) for name, sql in rows}


def check_schema(db):
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version not in (0, VERSION):
        raise ValueError("Unsupported database schema version")
    objects = schema_objects(db)
    # Only adopt the precise DDL shipped by the unversioned prototype.
    expected = {statement.split()[2]: " ".join(statement.split())
                for statement in SCHEMA.split(";") if statement.strip()}
    if objects != expected and (version or objects):
        raise ValueError("Incompatible database schema. Preserve the file and use a fresh database.")
    return version, bool(objects)


class Store:
    busy_seconds = 10

    def __init__(self, path):
        self.path = str(path)
        with self.tx(read=True) as db:
            if check_schema(db)[0] == VERSION:
                return
        with self.tx() as db:
            version, populated = check_schema(db)
            if version == VERSION:
                return
            if not populated:
                for statement in SCHEMA.split(";"):
                    if statement.strip():
                        db.execute(statement)
            db.execute(f"PRAGMA user_version={VERSION}")
            check_schema(db)

    @contextmanager
    def tx(self, *, read=False):
        db = sqlite3.connect(self.path, timeout=self.busy_seconds)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN" if read else "BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    @staticmethod
    def event(db, task_id, kind, detail):
        db.execute("INSERT INTO events(task_id,at,kind,detail) VALUES(?,?,?,?)",
                   (task_id, now(), kind, json.dumps(detail, ensure_ascii=True)))

    def submit(self, workflow, payload, priority, retries, timeout, status):
        task_id = uuid.uuid4().hex
        with self.tx() as db:
            db.execute("""INSERT INTO tasks(id,workflow,payload,priority,status,retries,timeout,created)
                          VALUES(?,?,?,?,?,?,?,?)""",
                       (task_id, workflow, json.dumps(payload), priority, status, retries, timeout, now()))
            self.event(db, task_id, status, {"workflow": workflow})
        return task_id

    def get(self, task_id):
        with self.tx(read=True) as db:
            row = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
            if row is None:
                raise KeyError(task_id)
            result = dict(row)
            result["payload"] = json.loads(result["payload"])
            result["result"] = json.loads(result["result"]) if result["result"] else None
            return result

    def history(self, task_id):
        self.get(task_id)
        with self.tx(read=True) as db:
            return [dict(row, detail=json.loads(row["detail"])) for row in db.execute(
                "SELECT * FROM events WHERE task_id=? ORDER BY seq", (task_id,))]

    def approve(self, task_id):
        with self.tx() as db:
            n = db.execute("UPDATE tasks SET approved=1,status='queued' WHERE id=? AND status='awaiting_approval'", (task_id,)).rowcount
            if not n:
                if db.execute("SELECT 1 FROM tasks WHERE id=?", (task_id,)).fetchone() is None:
                    raise KeyError(task_id)
                raise ValueError("Task is not awaiting approval")
            self.event(db, task_id, "approved", {"actor": "local operator"})

    def cancel(self, task_id):
        with self.tx() as db:
            row = db.execute("SELECT status FROM tasks WHERE id=?", (task_id,)).fetchone()
            if row is None:
                raise KeyError(task_id)
            if row["status"] in TERMINAL:
                return False
            status = "running" if row["status"] == "running" else "cancelled"
            db.execute("UPDATE tasks SET cancel_requested=1,status=? WHERE id=?", (status, task_id))
            self.event(db, task_id, "cancel_requested", {})
            if status == "cancelled":
                self.event(db, task_id, "cancelled", {})
            return True

    def claim(self):
        with self.tx() as db:
            row = db.execute("SELECT * FROM tasks WHERE status='queued' ORDER BY priority DESC,created,id LIMIT 1").fetchone()
            if not row:
                return None
            task_id = row["id"]
            db.execute("UPDATE tasks SET status='running',attempts=attempts+1 WHERE id=?", (task_id,))
            self.event(db, task_id, "started", {"attempt": row["attempts"]+1})
            return task_id

    def checkpoint_result(self, task_id, evidence):
        with self.tx() as db:
            db.execute("UPDATE tasks SET result=? WHERE id=? AND status='running'",
                       (json.dumps(evidence), task_id))
            self.event(db, task_id, "delegated", evidence)

    def progress(self, task_id, message):
        with self.tx() as db:
            self.event(db, task_id, "progress", {"message": message[:120]})

    def finish(self, task_id, status, result=None):
        for attempt in range(3):
            try:
                return self._finish_once(task_id, status, result)
            except sqlite3.OperationalError as exc:
                if getattr(exc, "sqlite_errorcode", 0) & 255 not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                    raise
                if attempt == 2:
                    raise RuntimeError("Database busy. Release the writer and restart the worker for recovery.") from exc
                time.sleep(0.05 * (attempt + 1))

    def _finish_once(self, task_id, status, result):
        with self.tx() as db:
            row = db.execute("SELECT * FROM tasks WHERE id=? AND status='running'", (task_id,)).fetchone()
            if not row:
                raise RuntimeError("Task is not running")
            if row["cancel_requested"]:
                status, result = "cancelled", None
            retry = status in {"failed", "timed_out"} and row["attempts"] <= row["retries"]
            self.event(db, task_id, status, {"attempt": row["attempts"], "result": result})
            next_status = "queued" if retry else status
            db.execute("UPDATE tasks SET status=?,result=? WHERE id=?",
                       (next_status, json.dumps(result) if result is not None else None, task_id))
            if retry:
                self.event(db, task_id, "retry_queued", {})

    def recover(self):
        # Called only while holding the exclusive worker lock.
        with self.tx() as db:
            for row in db.execute("SELECT id,cancel_requested FROM tasks WHERE status='running'").fetchall():
                status = "cancelled" if row["cancel_requested"] else "interrupted"
                db.execute("UPDATE tasks SET status=? WHERE id=?", (status, row["id"]))
                self.event(db, row["id"], status, {"reason": "previous worker stopped"})
