import json
import hashlib
import unittest
from pathlib import Path
from shared.course_manifest import verify_checksum
ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'staging/v06/module1-v2'
RID='day09-module1-mock-v2'


def text(cell):
    value=cell.get('source','')
    return ''.join(value) if isinstance(value,list) else value


class Day09ClarityDraftTests(unittest.TestCase):
    def test_versioned_structure_and_independent_task_are_unpublished(self):
        release=STAGE/'curriculum/releases'/RID
        manifest=json.loads((STAGE/'curriculum/manifest.json').read_text(encoding='utf-8'))
        entry=manifest['releases'][0]
        self.assertEqual(entry['release_id'],RID)
        self.assertFalse(entry['published'])
        self.assertEqual(len(entry['notebooks']),10)
        self.assertTrue(verify_checksum(entry,str(STAGE/'curriculum/releases')))
        independent=json.loads((release/'09_独立编程.ipynb').read_text(encoding='utf-8'))
        self.assertTrue(any(c['cell_type']=='code' and text(c)=='' for c in independent['cells']))
        self.assertFalse(any('____' in text(c) for c in independent['cells'] if c['cell_type']=='code'))
        self.assertIn('没有完整程序骨架','\n'.join(text(c) for c in independent['cells']))

    def test_lesson_removes_target_leakage_and_fits_scaler_after_split(self):
        release=STAGE/'curriculum/releases'/RID
        nb=json.loads((release/'02_知识点详细讲解.ipynb').read_text(encoding='utf-8'))
        code='\n'.join(text(c) for c in nb['cells'] if c['cell_type']=='code')
        split=code.index('train_test_split(')
        fit=code.index('scaler.fit_transform(X_train)')
        self.assertLess(split,fit)
        self.assertIn("X = enc.drop(columns=['Churn_Yes', 'Churn_No', 'ChurnFlag'])",code)
        self.assertNotIn('scaler.fit_transform(X)',code)

    def test_timed_test_has_prompt_for_every_code_blank(self):
        release=STAGE/'curriculum/releases'/RID
        nb=json.loads((release/'10_竞赛限时测试.ipynb').read_text(encoding='utf-8'))
        comments=[];blanks=0
        for cell in nb['cells']:
            if cell['cell_type']!='code':continue
            for line in text(cell).splitlines():
                if line.lstrip().startswith('# <'):
                    comments.append(line)
                if '____' in line:
                    blanks+=line.count('____')
                    self.assertTrue(comments and comments[-1].strip() not in ('# <14>',''),line)
        self.assertEqual(blanks,19)
        self.assertGreaterEqual(len(comments),17)

    def test_existing_published_day09_remains_untouched(self):
        original=ROOT/'curriculum/releases/day09-module1-mock'
        self.assertTrue((original/'08_限时测试.ipynb').exists())
        self.assertFalse((original/'09_独立编程.ipynb').exists())

if __name__=='__main__':unittest.main()
