import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REL=ROOT/'staging/v06/official-sample-alignment/curriculum/releases/day09-module1-mock-v2-inline'

def source(name):
    nb=json.loads((REL/name).read_text(encoding='utf-8'))
    return '\n'.join(''.join(c['source']) if isinstance(c.get('source'),list) else c.get('source','') for c in nb['cells'])

class Day09ModesTests(unittest.TestCase):
    def test_official_replay_is_explicit_about_original_scaling_order_and_leakage(self):
        text=source('02A_官方13步复刻.ipynb')
        self.assertIn('fit_transform(X)',text)
        self.assertLess(text.index('fit_transform(X)'),text.index('train_test_split(X_scaled'))
        self.assertIn('泄漏',text)
        self.assertIn('按原始步骤顺序复刻',text)

    def test_engineering_mode_splits_before_scaler_fit(self):
        text=source('02B_无泄漏工程流程.ipynb')
        self.assertLess(text.index('train_test_split(X,y'),text.index('scaler.fit_transform(Xtr)'))
        self.assertIn('scaler.transform(Xte)',text)
        self.assertIn("drop(columns=['Churn'])",text)

if __name__=='__main__':unittest.main()
