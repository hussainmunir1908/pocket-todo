import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

from pockettodo import cli


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["POCKETTODO_FILE"] = str(Path(self.tmp.name) / "todo.json")

    def tearDown(self):
        os.environ.pop("POCKETTODO_FILE", None)
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(list(argv))
        return code, out.getvalue()

    def test_add_then_list(self):
        self.run_cli("add", "buy milk")
        code, out = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("[ ] 1 buy milk", out)

    def test_done_marks_task(self):
        self.run_cli("add", "write report")
        self.run_cli("done", "1")
        _, out = self.run_cli("list")
        self.assertIn("[x] 1 write report", out)

    def test_done_unknown_id_fails(self):
        with contextlib.redirect_stderr(io.StringIO()):
            code, _ = self.run_cli("done", "9")
        self.assertEqual(code, 1)

    def test_add_with_valid_due_date(self):
        code, out = self.run_cli("add", "pay bills", "--due", "2020-01-01")
        self.assertEqual(code, 0)
        self.assertIn("due 2020-01-01", out)
        _, list_out = self.run_cli("list")
        self.assertIn("(due 2020-01-01)", list_out)

    def test_add_with_invalid_due_date_fails(self):
        for bad_date in ["not-a-date", "20261231", "2026-12", "26-12-31"]:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code, _ = self.run_cli("add", "bad date task", "--due", bad_date)
            self.assertEqual(code, 1)
            self.assertIn("Error: invalid date format", err.getvalue())

    def test_list_overdue_tasks(self):
        self.run_cli("add", "past task", "--due", "2000-01-01")
        self.run_cli("add", "future task", "--due", "2099-01-01")
        self.run_cli("add", "no due date")

        code, out = self.run_cli("list", "--overdue")
        self.assertEqual(code, 0)
        self.assertIn("past task", out)
        self.assertNotIn("future task", out)
        self.assertNotIn("no due date", out)

    def test_completed_past_task_is_not_overdue(self):
        self.run_cli("add", "done past task", "--due", "2000-01-01")
        self.run_cli("done", "1")

        code, out = self.run_cli("list", "--overdue")
        self.assertEqual(code, 0)
        self.assertNotIn("done past task", out)


if __name__ == "__main__":
    unittest.main()
