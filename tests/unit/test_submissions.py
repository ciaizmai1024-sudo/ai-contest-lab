import io
import os
import tempfile
import unittest

from portal.app.services import submissions as s


NB = b'{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":5}'


class SubmissionStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_versioned_immutable_snapshot_and_safe_read(self):
        sid, path, manifest = s.store_snapshot(self.tmp.name, 10, 'a'*32, 1,
            [('student.ipynb', io.BytesIO(NB))])
        self.assertTrue(os.path.isdir(path))
        self.assertEqual(os.stat(os.path.join(path, manifest[0]['stored_name'])).st_mode & 0o222, 0)
        self.assertTrue(s.safe_file(path, manifest[0]['stored_name']).is_file())
        self.assertIsNone(s.safe_file(path, '../student.ipynb'))
        sid2, path2, _ = s.store_snapshot(self.tmp.name, 10, 'a'*32, 2,
            [('student.ipynb', io.BytesIO(NB))])
        self.assertNotEqual(sid, sid2)
        self.assertNotEqual(path, path2)
        self.assertEqual(len(s.list_snapshots(self.tmp.name, 10, 'a'*32)), 2)

    def test_requires_notebook_valid_json_and_unique_names(self):
        with self.assertRaises(s.SubmissionError):
            s.store_snapshot(self.tmp.name, 10, 'a'*32, 1, [('readme.txt', io.BytesIO(b'x'))])
        with self.assertRaises(s.SubmissionError):
            s.store_snapshot(self.tmp.name, 10, 'a'*32, 1, [('x.ipynb', io.BytesIO(b'bad'))])
        with self.assertRaises(s.SubmissionError):
            s.store_snapshot(self.tmp.name, 10, 'a'*32, 1,
                             [('a.ipynb', io.BytesIO(NB)), ('a.ipynb', io.BytesIO(NB))])

    def test_snapshot_integrity_verification(self):
        sid, path, manifest = s.store_snapshot(self.tmp.name, 11, 'b'*32, 1,
            [('student.ipynb', io.BytesIO(NB))])
        self.assertEqual(s.verify_snapshot(path, manifest), (True, []))
        target = os.path.join(path, manifest[0]['stored_name'])
        os.chmod(target, 0o640)
        with open(target, 'rb') as f:
            original = f.read()
        with open(target, 'wb') as f:  # same length, different content -> SHA256 mismatch only
            f.write(original.replace(b'"nbformat_minor":5', b'"nbformat_minor":6'))
        ok, problems = s.verify_snapshot(path, manifest)
        self.assertFalse(ok); self.assertIn('SHA256', ';'.join(problems))
        # removing a file needs write permission on the (intentionally read-only) snapshot directory
        os.chmod(path, 0o750)
        os.remove(target)
        ok, problems = s.verify_snapshot(path, manifest)
        self.assertFalse(ok); self.assertIn('缺失', ';'.join(problems))

    def test_absolute_per_user_quota(self):
        old = s.MAX_USER_TOTAL
        try:
            s.MAX_USER_TOTAL = len(NB) + 1
            s.store_snapshot(self.tmp.name, 10, 'a'*32, 1, [('a.ipynb', io.BytesIO(NB))])
            with self.assertRaisesRegex(s.SubmissionError, '500MiB'):
                s.store_snapshot(self.tmp.name, 10, 'a'*32, 2, [('b.ipynb', io.BytesIO(NB))])
        finally:
            s.MAX_USER_TOTAL = old


if __name__ == '__main__':
    unittest.main()
