"""Regression tests for blocked official tender sources and stale-data safety."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fetch_tenders


class ForbiddenResponse:
    status_code = 403
    content = b"Forbidden"

    def raise_for_status(self):
        raise requests.HTTPError("403 Client Error: Forbidden")


class ForbiddenSession:
    def get(self, url, timeout):
        return ForbiddenResponse()


class TenderFetchHealthTests(unittest.TestCase):
    @patch.object(fetch_tenders, "playwright_candidates", return_value=[])
    @patch.object(fetch_tenders, "make_session", return_value=ForbiddenSession())
    def test_forbidden_list_keeps_diagnostics_and_fails(self, _session, _browser):
        diagnostics = []
        with self.assertRaisesRegex(RuntimeError, "HTTP 403"):
            fetch_tenders.scrape(diagnostics)
        self.assertTrue(diagnostics)
        self.assertEqual(diagnostics[0]["httpStatus"], 403)


if __name__ == "__main__":
    unittest.main()
