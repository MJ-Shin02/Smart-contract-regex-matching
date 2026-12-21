import json
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(find_spec("scrapy"), "선택 패키지 Scrapy 설치 시 실행")
class ScrapyReplayTest(unittest.TestCase):
    def test_exports_the_bundled_source_item(self):
        with tempfile.TemporaryDirectory() as work:
            output = Path(work) / "sample-result.json"
            subprocess.run(
                [sys.executable, "-m", "scrapy", "crawl", "codeGetter", "-O", str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
                timeout=60,
            )
            source = (ROOT / "examples" / "Identity.sol").read_text(encoding="utf-8")
            self.assertEqual(
                json.loads(output.read_text(encoding="utf-8")),
                [{"filename": "Identity", "sourceCode": source}],
            )
