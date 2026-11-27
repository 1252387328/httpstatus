import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from httpstatus.cli import main
from httpstatus.data import get_header, get_status, list_statuses, search_statuses


class TestHttpStatus(unittest.TestCase):
    def test_lookup_and_classes(self) -> None:
        s = get_status(429)
        self.assertIsNotNone(s)
        assert s is not None
        self.assertEqual(s.phrase, "Too Many Requests")
        self.assertEqual(s.category, "4xx")
        self.assertIsNone(get_status(999))
        self.assertTrue(all(x.category == "3xx" for x in list_statuses("3xx")))

    def test_search_and_headers(self) -> None:
        hits = search_statuses("redirect")
        codes = {h.code for h in hits}
        self.assertTrue({303, 307, 308}.issubset(codes))
        hdr = get_header("Cache-Control")
        self.assertIsNotNone(hdr)
        assert hdr is not None
        self.assertEqual(hdr.name, "Cache-Control")

    def test_cli_json_and_missing(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--json", "get", "204"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["phrase"], "No Content")

        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["get", "999"])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
