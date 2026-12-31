"""Exercise dispatch against inconsistent queue state in a disposable database."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from violet.engine import Violet


class RuntimePolicyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "queue.db"
        self.submitter = Violet(self.path)

    def assert_denied_before_dispatch(self, task):
        agent, provider = Mock(), Mock()
        worker = Violet(self.path, agent=agent, provider=provider)
        worker.run()
        row = worker.store.get(task)
        self.assertEqual((row["status"], row["attempts"]), ("denied", 1))
        self.assertIsNone(row["result"])
        self.assertEqual(worker.store.history(task)[-1]["kind"], "denied")
        agent.execute.assert_not_called()
        provider.summarize.assert_not_called()

    def test_queued_review_without_approval(self):
        task = self.submitter.submit("sample", workflow="review")
        with self.submitter.store.tx() as db:
            db.execute("UPDATE tasks SET status='queued' WHERE id=?", (task,))
        self.assert_denied_before_dispatch(task)

    def test_workflow_unregistered_after_submission(self):
        task = self.submitter.submit("sample")
        with self.submitter.store.tx() as db:
            db.execute("UPDATE tasks SET workflow='retired' WHERE id=?", (task,))
        self.assert_denied_before_dispatch(task)
