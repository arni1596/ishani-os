import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


class TaskLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        previous = Path.cwd()
        os.chdir(self.directory.name)
        self.addCleanup(os.chdir, previous)
        spec = importlib.util.spec_from_file_location("ishani_test_app", APP_PATH)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.module.app.config["TESTING"] = True
        self.client = self.module.app.test_client()

    def test_task_soft_deletion_and_restore(self):
        response = self.client.post("/add-task", data={"title": "Reconcile partial refund", "priority": "High"})
        self.assertEqual(response.status_code, 302)
        with self.module.get_db_connection() as db:
            task_id = db.execute("SELECT id FROM tasks").fetchone()[0]
        self.assertEqual(self.client.post(f"/delete-task/{task_id}").status_code, 302)
        with self.module.get_db_connection() as db:
            self.assertIsNotNone(db.execute("SELECT deleted_at FROM tasks WHERE id=?", (task_id,)).fetchone()[0])
        self.assertEqual(self.client.post(f"/restore/tasks/{task_id}").status_code, 302)
        with self.module.get_db_connection() as db:
            title, deleted = db.execute("SELECT title, deleted_at FROM tasks WHERE id=?", (task_id,)).fetchone()
            self.assertEqual(title, "Reconcile partial refund")
            self.assertIsNone(deleted)

    def test_restore_rejects_unknown_table(self):
        self.assertEqual(self.client.post("/restore/unrecognized/1").status_code, 400)
