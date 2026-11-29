import json
import unittest
from pathlib import Path
from portal.app.services.grading import accepted_blank,equivalent_expression
ROOT=Path(__file__).resolve().parents[2]

class NonExecutingGradingTests(unittest.TestCase):
 def test_ast_ignores_layout_and_quote_style_not_expression_structure(self):
  self.assertTrue(equivalent_expression("np . array ( [ 1, 2 ] )",'np.array([1,2])'))
  self.assertTrue(equivalent_expression('df["score"]',"df['score']"))
  self.assertFalse(equivalent_expression('"a  b"','"a b"'))
  self.assertFalse(equivalent_expression('2.0','2'))

 def test_blank_grading_uses_ast_then_conservative_fragment_text(self):
  self.assertTrue(accepted_blank(' np . mean ( x ) ',['np.mean(x)']))
  self.assertTrue(accepted_blank('arange',['arange','range']))
  self.assertFalse(accepted_blank('arange2',['arange','range']))
  self.assertFalse(accepted_blank('"has  spaces"',['"has spaces"']))

 def test_existing_question_bank_blank_answers_still_match(self):
  bank=json.loads((ROOT/'curriculum/question_bank/bank.json').read_text(encoding='utf-8'))
  blanks=[q for q in bank['questions'] if q['kind']=='blank']
  self.assertTrue(blanks)
  for q in blanks:self.assertTrue(accepted_blank(q['answer'],q.get('accepted',[])+[q['answer']]),q['id'])

 def test_malicious_expression_is_compared_not_executed(self):
  import tempfile
  from pathlib import Path
  with tempfile.TemporaryDirectory(prefix='v05-ast-test-') as tmp:
   target=Path(tmp)/'should-not-exist'
   payload=f"__import__('pathlib').Path({str(target)!r}).touch()"
   self.assertTrue(accepted_blank(payload,[payload]))
   self.assertFalse(target.exists())

if __name__=='__main__':unittest.main()
