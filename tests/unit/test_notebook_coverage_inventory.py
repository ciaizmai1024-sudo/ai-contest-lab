import hashlib
import tempfile
import unittest
from pathlib import Path
from tools.notebook_grading.coverage_inventory import inventory


class NotebookCoverageInventoryTests(unittest.TestCase):
    def test_registered_and_unregistered_and_hash_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'day01').mkdir()
            (root / 'day01' / 'a.ipynb').write_bytes(b'example')
            manifest = {'releases': [{'release_id': 'day01', 'published': True,
                                      'notebooks': ['a.ipynb', 'b.ipynb']}]}
            registry = {'notebooks': [{'release_id': 'day01', 'relative_path': 'a.ipynb',
                                      'template_sha256': hashlib.sha256(b'example').hexdigest(),
                                      'questions': [{'grader': 'ast_statement'}]}]}
            rows = inventory(manifest, registry, root)
            self.assertTrue(rows[0]['template_hash_matches'])
            self.assertFalse(rows[0]['execution_grading_verified'])
            self.assertFalse(rows[1]['registered'])
            self.assertFalse(rows[1]['exists'])
            (root / 'day01' / 'a.ipynb').write_bytes(b'changed')
            self.assertFalse(inventory(manifest, registry, root)[0]['template_hash_matches'])

    def test_does_not_follow_release_directory_symlink_outside_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            releases=base/'releases'
            outside=base/'outside'
            releases.mkdir()
            outside.mkdir()
            (outside/'a.ipynb').write_bytes(b'secret')
            (releases/'day01').symlink_to(outside,target_is_directory=True)
            manifest={'releases':[{'release_id':'day01','published':True,'notebooks':['a.ipynb']}]}
            rows=inventory(manifest,{'notebooks':[]},releases)
            self.assertFalse(rows[0]['exists'])
            self.assertIsNone(rows[0]['template_hash_matches'])

    def test_rejects_extra_registry_and_unsafe_path(self):
        manifest = {'releases': [{'release_id': 'day01', 'published': True, 'notebooks': []}]}
        registry = {'notebooks': [{'release_id': 'day01', 'relative_path': 'a.ipynb'}]}
        with self.assertRaises(ValueError):
            inventory(manifest, registry, Path('/tmp'))
        manifest['releases'][0]['notebooks'] = ['../outside.ipynb']
        with self.assertRaises(ValueError):
            inventory(manifest, {'notebooks': []}, Path('/tmp'))


if __name__ == '__main__':
    unittest.main()
