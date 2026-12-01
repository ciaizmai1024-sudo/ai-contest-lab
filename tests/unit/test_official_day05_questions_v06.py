import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'staging/v06/official-sample-alignment'

class OfficialDay05QuestionSetTests(unittest.TestCase):
    def test_40_unique_manual_prompts_are_staging_only_and_classified(self):
        data=json.loads((STAGE/'day05_official_question_registry.json').read_text(encoding='utf-8'))
        questions=data['questions']
        self.assertEqual(len(questions),40)
        self.assertEqual(len({q['question_id'] for q in questions}),40)
        self.assertEqual(sum(q['classification']=='A' for q in questions),4)
        self.assertTrue(all(q['answer_key_status'].startswith('NOT RUN') and not q['automatic_grading'] for q in questions))
        nb=json.loads((STAGE/'curriculum/releases/day05-feature-engineering-official-v2/01_官方考点专项.ipynb').read_text(encoding='utf-8'))
        codes=[c for c in nb['cells'] if c['cell_type']=='code']
        self.assertEqual(len(codes),40)
        self.assertTrue(all(c['source']=='' for c in codes))
        manifest=json.loads((STAGE/'curriculum/manifest.json').read_text(encoding='utf-8'))
        entry=next(e for e in manifest['releases'] if e['release_id']=='day05-feature-engineering-official-v2')
        self.assertFalse(entry['published'])
        self.assertEqual(entry['datasets'],[])
        self.assertEqual(entry['quality_gates'][0]['result'],'NOT RUN')

if __name__=='__main__':unittest.main()
