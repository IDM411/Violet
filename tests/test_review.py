import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from violet.contracts import AgentResult
from violet.engine import Violet


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "review.db"
        self.agent = Mock()
        self.agent.execute.return_value = AgentResult("completed", "proof")
        self.v = Violet(self.path, agent=self.agent)

    def test_timeout_retry_budget(self):
        self.agent.execute.side_effect = TimeoutError
        task = self.v.submit("synthetic timeout", retries=1)
        self.v.run(1)
        first = self.v.store.get(task)
        self.assertEqual((first["status"], first["attempts"]), ("queued", 1))

        worker = Violet(self.path, agent=self.agent)
        worker.run()
        final = worker.store.get(task)
        self.assertEqual((final["status"], final["attempts"]), ("timed_out", 2))
        self.assertEqual(self.agent.execute.call_count, 2)
        transitions = [e["kind"] for e in worker.store.history(task)
                       if e["kind"] in {"timed_out", "retry_queued"}]
        self.assertEqual(transitions, ["timed_out", "retry_queued", "timed_out"])

    def test_failed_and_unknown_outcomes(self):
        for outcome in ("failed", "unexpected"):
            with self.subTest(outcome=outcome):
                self.agent.execute.return_value = AgentResult(outcome, "tests broke")
                task = self.v.submit("example", retries=1)
                self.v.run()
                row = self.v.store.get(task)
                self.assertEqual((row["status"], row["attempts"]), ("failed", 2))
                self.assertEqual(row["result"]["evidence"], "tests broke")

    def test_summary_retry_after_restart(self):
        provider = Mock()
        provider.summarize.side_effect = RuntimeError("private")
        v = Violet(self.path, agent=self.agent, provider=provider)
        task = v.submit("example", retries=2)
        v.run(2)
        row = v.store.get(task)
        self.assertEqual(row["result"]["evidence"], "proof")
        self.assertNotIn("private", str(v.store.history(task)))
        self.v.run()
        self.assertEqual(self.v.store.get(task)["status"], "succeeded")
        self.agent.execute.assert_called_once()

    def test_maximum_evidence(self):
        self.agent.execute.return_value = AgentResult("completed", "x" * 4096)
        task = self.v.submit("example")
        self.v.run()
        result = self.v.store.get(task)["result"]
        self.assertEqual(len(result["evidence"]), 4096)
        self.assertLessEqual(len(result["summary"]), 4096)

    def test_adapter_permission_error(self):
        self.agent.execute.side_effect = PermissionError("private")
        task = self.v.submit("example", retries=1)
        self.v.run()
        row = self.v.store.get(task)
        self.assertEqual((row["status"], row["attempts"]), ("failed", 2))

    def test_read_during_writer(self):
        task = self.v.submit("example")
        db = sqlite3.connect(self.path)
        self.addCleanup(db.close)
        db.execute("BEGIN IMMEDIATE")
        self.assertEqual(self.v.store.get(task)["status"], "queued")

    def test_resumed_checkpoint_failure_keeps_evidence(self):
        for error in (sqlite3.OperationalError, TimeoutError):
            with self.subTest(error=error):
                agent = Mock()
                agent.execute.return_value = AgentResult("completed", "proof")
                provider = Mock()
                provider.summarize.side_effect = RuntimeError("synthetic failure")
                first = Violet(self.path, agent=agent, provider=provider)
                task = first.submit("example", retries=2)
                first.run(1)

                second = Violet(self.path, agent=agent)
                second.store.progress = Mock(side_effect=error)
                second.run(1)
                saved = second.store.get(task)["result"] or {}

                Violet(self.path, agent=agent).run(1)
                final = first.store.get(task)
                self.assertEqual((saved.get("outcome"), saved.get("evidence"),
                                  agent.execute.call_count, final["status"], final["attempts"]),
                                 ("completed", "proof", 1, "succeeded", 3))

    def test_cancellation_before_final_commit(self):
        task = self.v.submit("synthetic late cancellation", retries=1)
        operator = Violet(self.path)
        finish = self.v.store.finish

        def cancel_then_finish(task_id, status, result):
            self.assertEqual(status, "succeeded")
            self.assertTrue(operator.store.cancel(task_id))
            finish(task_id, status, result)

        self.v.store.finish = cancel_then_finish
        self.v.run()
        row = operator.store.get(task)
        self.assertEqual((row["status"], row["attempts"], row["result"]),
                         ("cancelled", 1, None))
        events = [event["kind"] for event in operator.store.history(task)]
        self.assertEqual(events[-2:], ["cancel_requested", "cancelled"])
        self.assertNotIn("succeeded", events)
        self.assertNotIn("retry_queued", events)

    def test_step_limit(self):
        def excessive_progress(request, checkpoint):
            for _ in range(600):
                checkpoint("synthetic progress")
            return AgentResult("completed", "unexpected")

        self.agent.execute.side_effect = excessive_progress
        task = self.v.submit("checkpoint budget", timeout=30)
        self.v.run()
        row = self.v.store.get(task)
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["result"], {"error_type": "LimitExceeded"})
        events = self.v.store.history(task)
        self.assertEqual(sum(e["kind"] == "progress" for e in events), 512)
        self.assertNotIn("delegated", [e["kind"] for e in events])

    def test_submit_bounds(self):
        invalid = {
            "priority": (-11, 11, True),
            "retries": (-1, 4, False),
            "timeout": (-1, 0, 31, True, float("inf")),
            "workflow": ("", "x" * 65),
        }
        for field, values in invalid.items():
            for value in values:
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    self.v.submit("synthetic", **{field: value})
        self.assertIsNone(self.v.store.claim())
        for priority, retries, timeout in [(-10, 0, 0.01), (10, 3, 30)]:
            task = self.v.submit("edge", priority=priority, retries=retries, timeout=timeout)
            self.assertEqual(self.v.store.get(task)["status"], "queued")

    def test_run_bounds(self):
        task = self.v.submit("pending")
        for limit in (0, -1, 101, True, 1.5):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                self.v.run(max_tasks=limit)
        self.assertEqual(self.v.store.get(task)["attempts"], 0)
        self.v.run(max_tasks=100)
        self.assertEqual(self.v.store.get(task)["status"], "succeeded")
