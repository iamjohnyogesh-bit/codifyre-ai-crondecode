import io
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr

from crondecode.cli import main


class CliTests(unittest.TestCase):
    def test_text_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["*/30 * * * *", "--next", "3",
                       "--start", "2026-12-08T13:00"])
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("Meaning", out)
        self.assertIn("2026-12-08 13:30", out)

    def test_json_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["@daily", "--next", "2",
                       "--start", "2026-12-08T00:00", "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["next"][0], "2026-12-09T00:00:00")

    def test_bad_expression(self):
        err = io.StringIO()
        with redirect_stderr(err):
            rc = main(["not a cron"])
        self.assertEqual(rc, 2)
        self.assertIn("error", err.getvalue())

    def test_html_written(self):
        import os, tempfile
        path = os.path.join(tempfile.mkdtemp(), "dash.html")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["0 9 * * MON-FRI", "--html", path,
                       "--start", "2026-12-08T00:00"])
        self.assertEqual(rc, 0)
        with open(path, encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("crondecode", page)
        self.assertIn("Switch to light", page)


if __name__ == "__main__":
    unittest.main()
