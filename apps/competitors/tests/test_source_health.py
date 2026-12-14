"""Do not mark historical seed data as a successful daily discovery."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect


class CollectorHealthTests(unittest.TestCase):
    def test_no_live_source_fails_before_writing_records(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            data = directory / "records.json"
            seeds = directory / "seed_urls.json"
            data.write_text('{"projects":[{"url":"https://example.org/old"}]}', encoding="utf-8")
            seeds.write_text('["https://ggzy.luan.gov.cn/jyxx/001001/001001012/20221104/af434440-79fc-44b1-9262-1aa45b888cf3.html"]', encoding="utf-8")
            original = data.read_bytes()
            with patch.object(collect, "DATA", data), patch.object(collect, "SEEDS", seeds), patch.object(collect, "enumerate_urls", return_value=iter(())):
                with self.assertRaisesRegex(RuntimeError, "官网列表未发现"):
                    collect.run(no_browser=True)
            self.assertEqual(data.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
