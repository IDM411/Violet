import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from violet.engine import Violet
from violet.storage import Store


class StorageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "state.db"

    def connect(self):
        db = sqlite3.connect(self.path)
        self.addCleanup(db.close)
        return db

    def test_upgrade_preserves_queue_and_history(self):
        v = Violet(self.path)
        task = v.submit("sample")
        history = v.store.history(task)
        db = self.connect()
        db.execute("PRAGMA user_version=0")
        reopened = Violet(self.path)
        self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
        self.assertEqual(reopened.store.history(task), history)
        reopened.run()
        self.assertEqual(reopened.store.get(task)["status"], "succeeded")

    def test_refuse_unknown_version_without_mutation(self):
        db = self.connect()
        db.execute("PRAGMA user_version=42")
        with self.assertRaisesRegex(ValueError, "schema"):
            Store(self.path)
        self.assertEqual(db.execute("SELECT count(*) FROM sqlite_master").fetchone()[0], 0)

    def test_refuse_newer_version_of_known_layout(self):
        Violet(self.path).submit("synthetic")
        db = self.connect()
        db.execute("PRAGMA user_version=42")
        before = list(db.iterdump())
        with self.assertRaisesRegex(ValueError, "version"):
            Store(self.path)
        self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 42)
        self.assertEqual(list(db.iterdump()), before)

    def test_refuse_partial_legacy_schema(self):
        db = self.connect()
        db.execute("CREATE TABLE tasks(id TEXT PRIMARY KEY)")
        before = list(db.iterdump())
        with self.assertRaisesRegex(ValueError, "schema"):
            Store(self.path)
        self.assertEqual(list(db.iterdump()), before)

    def test_fresh_reader_during_reserved_write(self):
        task = Violet(self.path).submit("sample")
        db = self.connect()
        db.execute("BEGIN IMMEDIATE")
        with patch.object(Store, "busy_seconds", 0.01):
            self.assertEqual(Violet(self.path).store.get(task)["status"], "queued")

    def test_finalization_retries_only_storage(self):
        v = Violet(self.path)
        task = v.submit("sample")
        db = self.connect()
        original = v.store.finish
        def locked(*args):
            db.execute("BEGIN IMMEDIATE")
            with patch("violet.storage.time.sleep", side_effect=lambda _: db.rollback()):
                original(*args)
        with patch.object(Store, "busy_seconds", 0.01), patch.object(v.store, "finish", locked):
            v.run()
        self.assertEqual(v.store.get(task)["status"], "succeeded")
        self.assertEqual(v.store.get(task)["attempts"], 1)
        self.assertEqual(sum(e["kind"] == "delegated" for e in v.store.history(task)), 1)

    def test_persistent_contention_recovers_without_replay(self):
        v = Violet(self.path)
        task = v.submit("sample", retries=2)
        db = self.connect()
        original = v.store.finish
        def locked(*args):
            db.execute("BEGIN IMMEDIATE")
            original(*args)
        with patch.object(Store, "busy_seconds", 0.01), patch.object(v.store, "finish", locked):
            with self.assertRaisesRegex(RuntimeError, "restart"):
                v.run()
        db.rollback()
        Violet(self.path).run()
        row = v.store.get(task)
        self.assertEqual((row["status"], row["attempts"]), ("interrupted", 1))
        self.assertEqual(row["result"]["outcome"], "completed")

    def test_cli_cancel_finished_task(self):
        v = Violet(self.path)
        task = v.submit("synthetic")
        v.run()
        history = v.store.history(task)
        result = subprocess.run(
            [sys.executable, "-m", "violet", "--db", str(self.path), "cancel", task],
            capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"cancel_requested": False})
        self.assertEqual(v.store.history(task), history)

    def test_cli_unknown_id(self):
        for command in ("status", "history", "cancel", "approve"):
            with self.subTest(command=command):
                self.assert_unknown_id(command)

    def assert_unknown_id(self, command):
        result = subprocess.run([sys.executable, "-m", "violet", "--db", str(self.path),
                                 command, "nope"], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown task ID", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_lock_after_agent_return_preserves_evidence(self):
        from unittest.mock import Mock
        from violet.contracts import AgentResult

        writer = self.connect()
        agent = Mock()

        def delegate(request, checkpoint):
            if agent.execute.call_count == 1:
                writer.execute("BEGIN IMMEDIATE")
            return AgentResult("completed", "proof")

        agent.execute.side_effect = delegate
        v = Violet(self.path, agent=agent)
        task = v.submit("synthetic", retries=1)
        finish = v.store.finish

        def release_before_finish(*args):
            # Hold the competing write through the first post-agent write only.
            writer.rollback()
            finish(*args)

        with patch.object(Store, "busy_seconds", 0.02), patch.object(
                v.store, "finish", release_before_finish):
            v.run(1)
            saved = v.store.get(task)["result"]
        Violet(self.path, agent=agent).run(1)
        row = v.store.get(task)
        self.assertEqual(saved["error_type"], "OperationalError")
        self.assertEqual((saved.get("outcome"), saved.get("evidence"),
                          agent.execute.call_count, row["status"]),
                         ("completed", "proof", 1, "succeeded"))
