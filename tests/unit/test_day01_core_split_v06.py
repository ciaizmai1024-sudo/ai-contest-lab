import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REL=ROOT/'staging/v06/official-sample-alignment/curriculum/releases/day01-numpy-v1-v2-core'

class Day01CoreSplitTests(unittest.TestCase):
    def test_noncore_apis_moved_to_optional_and_core_independent_task_is_array_based(self):
        core=json.loads((REL/'01_知识点讲解.ipynb').read_text(encoding='utf-8'))
        text='\n'.join(''.join(c.get('source',[])) if isinstance(c.get('source'),list) else c.get('source','') for c in core['cells'])
        for api in ('genfromtxt','linspace','nan_to_num','nanmean'):
            self.assertNotIn(api,text)
        ext=json.loads((REL/'13_选学拓展.ipynb').read_text(encoding='utf-8'))
        exttext='\n'.join(''.join(c.get('source',[])) if isinstance(c.get('source'),list) else c.get('source','') for c in ext['cells'])
        for api in ('genfromtxt','linspace','nan_to_num','nanmean'):
            self.assertIn(api,exttext)
        task=json.loads((REL/'09_独立编程.ipynb').read_text(encoding='utf-8'))
        prompt=''.join(task['cells'][0]['source'])
        self.assertIn('argsort',prompt)
        self.assertNotIn('data/day01_scores.csv',prompt)
        self.assertNotIn('genfromtxt',prompt)
        self.assertEqual(task['cells'][1]['source'],'')

    def test_release_is_additive_unpublished(self):
        m=json.loads((ROOT/'staging/v06/official-sample-alignment/curriculum/manifest.json').read_text())
        e=next(x for x in m['releases'] if x['release_id']=='day01-numpy-v1-v2-core')
        self.assertFalse(e['published'])
        self.assertIn('13_选学拓展.ipynb',e['notebooks'])
        self.assertTrue((ROOT/'curriculum/releases/day01-numpy-v1').is_dir())

if __name__=='__main__':unittest.main()
