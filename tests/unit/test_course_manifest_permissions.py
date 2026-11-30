import stat
import tempfile
import unittest
from pathlib import Path
from shared import course_manifest


class CourseManifestPermissionsTests(unittest.TestCase):
    def test_save_sets_public_read_mode_even_if_reusing_restrictive_temp_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest=Path(tmp)/'manifest.json'
            temp=Path(str(manifest)+'.tmp')
            temp.write_text('stale temp file',encoding='utf-8')
            temp.chmod(0o600)
            course_manifest.save(str(manifest),[])
            self.assertEqual(stat.S_IMODE(manifest.stat().st_mode),0o644)
            self.assertEqual(course_manifest.load_all(str(manifest)),[])


if __name__=='__main__':
    unittest.main()
