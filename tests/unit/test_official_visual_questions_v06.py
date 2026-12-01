import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'staging/v06/official-sample-alignment'
class OfficialVisualQuestionsTests(unittest.TestCase):
    def test_18_direct_visual_prompts_are_blank_staged_and_cell_mapped(self):
        reg=json.loads((STAGE/'day06_07_official_question_registry.json').read_text(encoding='utf-8'))
        qs=reg['questions']
        self.assertEqual(len(qs),18)
        self.assertEqual(len({q['question_id'] for q in qs}),18)
        self.assertTrue(all(q['classification']=='A' and q['auto_grading'] is False for q in qs))
        nb=json.loads((STAGE/'curriculum/releases/module1-official-visualization-v2/01_官方图表考点专项.ipynb').read_text(encoding='utf-8'))
        code=[c for c in nb['cells'] if c['cell_type']=='code']
        self.assertEqual(len(code),18)
        self.assertTrue(all(c['source']=='' for c in code))
        m=json.loads((STAGE/'curriculum/manifest.json').read_text(encoding='utf-8'))
        e=next(x for x in m['releases'] if x['release_id']=='module1-official-visualization-v2')
        self.assertFalse(e['published'])
        self.assertEqual(e['quality_gates'][0]['result'],'NOT RUN')
if __name__=='__main__':unittest.main()
