import json
import tempfile
import unittest
from pathlib import Path
from tools.courses.audit_module1_v06 import ROOT, audit
from tools.courses.build_day05_clarity_v06 import SOURCE, build
from tools.courses.build_day01_clarity_v06 import SOURCE as DAY01_SOURCE, build as build_day01


def src(cell):
    value = cell.get('source', '')
    return ''.join(value) if isinstance(value, list) else value


def code_lines(nb):
    return [line for cell in nb['cells'] if cell.get('cell_type') == 'code'
            for line in src(cell).splitlines() if line.strip() and not line.lstrip().startswith('#')]


class Module1ClarityTests(unittest.TestCase):
    def test_inventory_covers_every_published_module1_notebook(self):
        manifest = json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
        rows = audit(manifest, ROOT/'curriculum/releases')
        expected = sum(len(r['notebooks']) for r in manifest['releases']
                       if r.get('published') and r.get('module') == 'module1')
        self.assertEqual(len(rows), expected)
        self.assertTrue(any(r['release_id'] == 'day05-feature-engineering' and r['notebook'] == '04_参数填空.ipynb' for r in rows))

    def test_day01_supplement_preserves_original_cells_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/'day01'
            build_day01(DAY01_SOURCE, target)
            original = json.loads((DAY01_SOURCE/'01_知识点讲解.ipynb').read_text(encoding='utf-8'))
            revised = json.loads((target/'01_知识点讲解.ipynb').read_text(encoding='utf-8'))
            self.assertEqual(revised['cells'][:len(original['cells'])], original['cells'])
            combined = '\n'.join(src(c) for c in revised['cells'])
            for term in ('genfromtxt', 'skip_header', 'delimiter', 'nan_to_num', '[::-1]'):
                self.assertIn(term, combined)
            with self.assertRaises(FileExistsError):
                build_day01(DAY01_SOURCE, target)

    def test_day05_revision_is_additive_and_preserves_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/'revision'
            build(SOURCE, target)
            for name in ('03_函数名填空.ipynb', '04_参数填空.ipynb', '05_完整代码补全.ipynb', '07_独立实训.ipynb', '08_限时测试.ipynb'):
                old = json.loads((SOURCE/name).read_text(encoding='utf-8'))
                new = json.loads((target/name).read_text(encoding='utf-8'))
                self.assertEqual(code_lines(old), code_lines(new), name)
            nb = json.loads((target/'04_参数填空.ipynb').read_text(encoding='utf-8'))
            combined = '\n'.join(src(c) for c in nb['cells'])
            self.assertIn('金额大于或等于 200', combined)
            self.assertIn('金额 199', combined)
            self.assertIn('values.apply(lambda n: n >= 60)', combined)
            lesson = json.loads((target/'01_知识点讲解.ipynb').read_text(encoding='utf-8'))
            self.assertIn('groupby', '\n'.join(src(c) for c in lesson['cells']))
            quiz = json.loads((target/'08_限时测试.ipynb').read_text(encoding='utf-8'))
            self.assertIn('金额≥200', '\n'.join(src(c) for c in quiz['cells']))
            with self.assertRaises(FileExistsError):
                build(SOURCE, target)


if __name__ == '__main__':
    unittest.main()
