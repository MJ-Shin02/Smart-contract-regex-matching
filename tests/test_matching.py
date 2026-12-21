import unittest
from pathlib import Path

from contractCodeGetter.matching import match_source


ROOT = Path(__file__).resolve().parents[1]


class MatchingTest(unittest.TestCase):
    def test_identity_preserves_original_candidate_decisions(self):
        source = (ROOT / "examples" / "Identity.sol").read_text(encoding="utf-8")
        self.assertEqual(
            match_source(source),
            {
                "reentrancy": True,
                "integeroverflow": True,
                "publictoexternal": False,
                "uncheckedcallreturnvalue": False,
            },
        )

    def test_empty_input_has_no_candidates(self):
        self.assertFalse(any(match_source("").values()))

    def test_keyword_checks_use_joined_matches(self):
        # 일반 텍스트도 매칭 대상이므로 주석만으로 후처리 조건을 확인한다.
        self.assertTrue(match_source("// function demo() public {")["publictoexternal"])
        self.assertFalse(match_source("// function demo() public")["publictoexternal"])
        self.assertTrue(match_source("// send.")["uncheckedcallreturnvalue"])
        self.assertFalse(match_source("// send")["uncheckedcallreturnvalue"])
