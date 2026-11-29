import json
import os
import tempfile
import unittest
from pathlib import Path
from portal.app.services.grading import exact_answer_match

ROOT=Path(__file__).resolve().parents[2]


class StrictPracticeGradingTests(unittest.TestCase):
    def test_punctuation_and_all_visible_spaces_are_exact(self):
        self.assertTrue(exact_answer_match("a, b", ["a, b"]))
        self.assertFalse(exact_answer_match("a,b", ["a, b"]))
        self.assertFalse(exact_answer_match(" a, b", ["a, b"]))
        self.assertFalse(exact_answer_match("a, b ", ["a, b"]))
        self.assertFalse(exact_answer_match("a， b", ["a, b"]))
        self.assertFalse(exact_answer_match("[1,2,3]", ["[1, 2, 3]"]))

    def test_only_transport_newline_encoding_is_canonicalized(self):
        self.assertTrue(exact_answer_match("line1\r\nline2", ["line1\nline2"]))
        self.assertFalse(exact_answer_match("line1\nline2 ", ["line1\nline2"]))

    def test_every_existing_bank_blank_canonical_answer_still_matches(self):
        bank=json.loads((ROOT/"curriculum/question_bank/bank.json").read_text(encoding="utf-8"))
        blanks=[q for q in bank["questions"] if q["kind"]=="blank"]
        self.assertTrue(blanks)
        for q in blanks:
            self.assertTrue(exact_answer_match(q["answer"],q.get("accepted",[])+[q["answer"]]),q["id"])

    def test_comparison_does_not_execute_or_interpret_code(self):
        with tempfile.TemporaryDirectory(prefix="v05-strict-grade-") as tmp:
            target=Path(tmp)/"must-not-exist"
            payload=f"__import__('pathlib').Path({str(target)!r}).touch()"
            self.assertTrue(exact_answer_match(payload,[payload]))
            self.assertFalse(target.exists())


if __name__=="__main__":unittest.main()
