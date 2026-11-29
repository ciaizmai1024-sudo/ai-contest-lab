import json
import tempfile
import unittest
from pathlib import Path
from portal.app.services.grading import accepted_blank,equivalent_expression,practice_answer_matches
ROOT=Path(__file__).resolve().parents[2]


class TolerantPracticeGradingTests(unittest.TestCase):
    def test_whitespace_and_punctuation_are_tolerated(self):
        self.assertTrue(practice_answer_matches('a, b',['a b']))
        self.assertTrue(practice_answer_matches('  a :   b  ',['a,b']))
        self.assertTrue(practice_answer_matches('[1:2:3]',['[1, 2, 3]']))
        self.assertTrue(practice_answer_matches('a，b',['a.b']))
        self.assertFalse(practice_answer_matches('a,b',['ab']))

    def test_content_order_and_signed_numbers_remain_significant(self):
        self.assertFalse(practice_answer_matches('b,a',['a,b']))
        self.assertFalse(practice_answer_matches('[1,-2]',['[1,2]']))
        self.assertFalse(practice_answer_matches('[1,2,4]',['[1,2,3]']))
        self.assertFalse(practice_answer_matches('',''))

    def test_line_ending_and_whitespace_normalization(self):
        self.assertTrue(practice_answer_matches('line1\r\nline2',['line1\nline2']))
        self.assertTrue(practice_answer_matches('line1\n  line2',['line1 line2']))

    def test_blank_code_uses_ast_format_tolerance_without_ignoring_operators(self):
        self.assertTrue(accepted_blank('np . array ( [1,2] )',['np.array([1, 2])']))
        self.assertTrue(accepted_blank(' <= ',['<=']))
        self.assertFalse(accepted_blank('<',['<=']))
        self.assertFalse(accepted_blank('x-y',['x+y']))

    def test_all_existing_bank_blank_canonical_answers_still_match(self):
        bank=json.loads((ROOT/'curriculum/question_bank/bank.json').read_text(encoding='utf-8'))
        blanks=[q for q in bank['questions'] if q['kind']=='blank']
        self.assertTrue(blanks)
        for q in blanks:
            self.assertTrue(accepted_blank(q['answer'],q.get('accepted',[])+[q['answer']]),q['id'])

    def test_ast_helpers_are_non_executing_and_preserve_expression_semantics(self):
        self.assertTrue(equivalent_expression('np.array([1, 2])','np . array ( [1,2] )'))
        self.assertFalse(equivalent_expression('"a  b"','"a b"'))
        with tempfile.TemporaryDirectory(prefix='v05-practice-match-') as tmp:
            target=Path(tmp)/'should-not-exist'
            payload=f"__import__('pathlib').Path({str(target)!r}).touch()"
            self.assertTrue(accepted_blank(payload,[payload]))
            self.assertFalse(target.exists())

if __name__=='__main__':unittest.main()
