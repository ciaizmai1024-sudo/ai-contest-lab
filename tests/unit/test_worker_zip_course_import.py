import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = [
    'worker-module1-taskbook-bundle-v3-inline',
    'worker-module2-taskbook-bundle-v2',
    'worker-module3-taskbook-bundle-v2',
]


class WorkerZipCourseImportTests(unittest.TestCase):
    def test_bundles_are_relative_group_scoped_and_no_cached_outputs_or_answer_sheet(self):
        manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
        entries={r['release_id']:r for r in manifest['releases']}
        for rid in IDS:
            with self.subTest(release=rid):
                entry=entries[rid]
                self.assertIn('worker',entry.get('groups',[]))
                self.assertIsInstance(entry['published'], bool)
                self.assertTrue(entry['checksum']['value'])
                root=ROOT/'curriculum/releases'/rid
                self.assertTrue((root/'assets').is_dir())
                self.assertTrue((root/'README.md').is_file())
                self.assertFalse((root/'学习资料/01_57个考点与参考答案速查.md').exists())
                for rel in entry['notebooks']:
                    nb=json.loads((root/rel).read_text(encoding='utf-8'))
                    for cell in nb['cells']:
                        if cell['cell_type']!='code':continue
                        source=''.join(cell['source']) if isinstance(cell['source'],list) else cell['source']
                        self.assertNotIn('/Users/',source)
                        self.assertEqual(cell.get('outputs',[]),[])
                        self.assertIsNone(cell.get('execution_count'))

    def test_task1_paths_are_workdir_relative_and_inline_is_initialized_before_pyplot(self):
        root=ROOT/'curriculum/releases/worker-module1-taskbook-bundle-v3-inline'
        entry=next(e for e in json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))['releases']
                   if e['release_id']=='worker-module1-taskbook-bundle-v3-inline')
        task=next(n for n in entry['notebooks'] if n.startswith('task1_'))
        nb=json.loads((root/task).read_text(encoding='utf-8'))
        sources=[''.join(c.get('source',[])) for c in nb['cells'] if c['cell_type']=='code']
        setup=next(s for s in sources if 'import matplotlib.pyplot as plt' in s)
        self.assertIn('Path.cwd()',setup)
        self.assertNotIn('/Users/',setup)
        self.assertLess(setup.index('run_line_magic("matplotlib", "inline")'),setup.index('import matplotlib.pyplot as plt'))

if __name__=='__main__':
    unittest.main()
