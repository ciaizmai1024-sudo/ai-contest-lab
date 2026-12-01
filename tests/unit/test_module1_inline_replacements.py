import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDENT_PAIRS = [
    ('sample-student-m1-v1', 'sample-student-m1-v1-v2-inline'),
    ('day06-matplotlib', 'day06-matplotlib-v3-inline'),
    ('day06-matplotlib-v2-inline', 'day06-matplotlib-v3-inline'),
    ('day07-seaborn', 'day07-seaborn-v2-inline'),
    ('day08-sklearn', 'day08-sklearn-v2-inline'),
    ('day09-module1-mock', 'day09-module1-mock-v3-inline'),
    ('day09-module1-mock-v2-inline', 'day09-module1-mock-v3-inline'),
    ('module1-official-visualization-v2', 'module1-official-visualization-v2-inline'),
]


class Module1InlineReplacementTests(unittest.TestCase):
    def test_inline_releases_replace_course_catalog_entries_not_user_files(self):
        entries = json.loads((ROOT / 'curriculum/manifest.json').read_text(encoding='utf-8'))['releases']
        by_id = {entry['release_id']: entry for entry in entries}
        pairs = STUDENT_PAIRS + [
            ('worker-module1-text-preprocess-v1', 'worker-module1-taskbook-bundle-v3-inline'),
            ('worker-module1-text-preprocess-v2-inline', 'worker-module1-taskbook-bundle-v3-inline'),
        ]
        for old_id, current_id in pairs:
            with self.subTest(old=old_id, current=current_id):
                self.assertFalse(by_id[old_id]['published'])
                self.assertTrue(by_id[current_id]['published'])
                self.assertIn('inline', current_id)
                self.assertTrue((ROOT / 'curriculum/releases' / old_id).is_dir())
                self.assertTrue((ROOT / 'curriculum/releases' / current_id).is_dir())
                self.assertNotEqual(by_id[old_id]['destination'], by_id[current_id]['destination'])

if __name__ == '__main__':
    unittest.main()
