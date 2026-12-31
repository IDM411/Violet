"""Single-worker workflow execution with cooperative resource limits."""
from dataclasses import asdict
from contextlib import contextmanager
import math
from pathlib import Path
import sqlite3
import time
from .contracts import (DevelopmentRequest, AgentResult, SummaryRequest, SummaryResult,
                        MockAI, SimulatedAgent, Registry, Tool, validate)
from .policy import Policy, PolicyDenied
from .storage import Store

class AgentFailed(Exception):
    pass


class Cancelled(Exception):
    pass

class LimitExceeded(Exception):
    pass

@contextmanager
def worker_lock(path):
    # Separate database: holding this transaction does not block queue/cancel operations.
    db = sqlite3.connect(str(Path(path).resolve()) + ".worker-lock", timeout=0)
    try:
        try:
            db.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            raise RuntimeError("Another worker is active or lock unavailable") from exc
        yield
    finally:
        db.close()

class Violet:
    def __init__(self, path, agent=None, provider=None):
        self.store = Store(path)
        self.policy = Policy()
        agent = agent or SimulatedAgent()
        provider = provider or MockAI()
        self.registry = Registry([
            Tool("delegate", DevelopmentRequest, AgentResult, agent.execute),
            Tool("summarize", SummaryRequest, SummaryResult, lambda request, _: provider.summarize(request)),
        ])

    def submit(self, description, *, workflow="development", scenario="success",
               priority=0, retries=0, timeout=5.0):
        payload = asdict(DevelopmentRequest(description, scenario))
        validate(DevelopmentRequest, payload)
        if type(priority) is not int or not -10 <= priority <= 10:
            raise ValueError("Priority must be -10..10")
        if type(retries) is not int or not 0 <= retries <= 3:
            raise ValueError("Retries must be 0..3")
        if type(timeout) not in {int, float} or not math.isfinite(timeout) or not 0 < timeout <= 30:
            raise ValueError("Timeout must be >0 and <=30 seconds")
        if type(workflow) is not str or not 1 <= len(workflow) <= 64:
            raise ValueError("Invalid workflow")
        try:
            rule = self.policy.workflow(workflow)
            status = "awaiting_approval" if rule.approval_required else "queued"
        except PolicyDenied:
            status = "denied"
        return self.store.submit(workflow, payload, priority, retries, timeout, status)

    def run(self, max_tasks=100):
        if type(max_tasks) is not int or not 1 <= max_tasks <= 100:
            raise ValueError("Max tasks must be 1..100")
        with worker_lock(self.store.path):
            self.store.recover()
            for _ in range(max_tasks):
                task_id = self.store.claim()
                if task_id is None:
                    break
                self._execute(task_id)

    def _execute(self, task_id):
        task = self.store.get(task_id)
        deadline = time.monotonic() + task["timeout"]
        steps = 0

        def checkpoint(message):
            nonlocal steps
            if self.store.get(task_id)["cancel_requested"]:
                raise Cancelled()
            if time.monotonic() >= deadline:
                raise TimeoutError()
            steps += 1
            if steps > 512:
                raise LimitExceeded()
            self.store.progress(task_id, message)

        def authorize(tool):
            self.policy.authorize(task["workflow"], tool, bool(task["approved"]))

        previous = task["result"] or {}
        evidence = {}
        try:
            # Keep completed work even if the first progress write fails.
            if previous.get("outcome") == "completed":
                evidence = {key: previous[key] for key in ("outcome", "evidence")}
            checkpoint("workflow started")
            authorize("delegate")
            if evidence:
                checkpoint("resuming summary")
            else:
                evidence = self.registry.invoke("delegate", task["payload"], authorize, checkpoint)
                if evidence["outcome"] != "completed":
                    if evidence["outcome"] != "failed":
                        evidence["error_type"] = "InvalidOutcome"
                    raise AgentFailed()
                self.store.checkpoint_result(task_id, evidence)
                checkpoint("completed:delegate")
            summary = self.registry.invoke("summarize", evidence, authorize, checkpoint)
            checkpoint("completed:summarize")
            checkpoint("workflow validated")
            status, result = "succeeded", {**evidence, **summary}
        except AgentFailed:
            status, result = "failed", evidence
        except Cancelled:
            status, result = "cancelled", None
        except TimeoutError:
            status, result = "timed_out", evidence or None
        except PolicyDenied:
            status, result = "denied", None
        except Exception as exc:
            status, result = "failed", {**evidence, "error_type": type(exc).__name__}
        self.store.finish(task_id, status, result)
