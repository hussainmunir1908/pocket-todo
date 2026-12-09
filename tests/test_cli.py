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

    def test_export_csv(self):
        self.run_cli("add", "item 1")
        self.run_cli("add", "item, 2")
        code, out = self.run_cli("export")
        self.assertEqual(code, 0)
        expected = "id,title,done\n1,item 1,False\n2,\"item, 2\",False\n"
        self.assertEqual(out.replace("\r\n", "\n"), expected)


if __name__ == "__main__":
    unittest.main()
