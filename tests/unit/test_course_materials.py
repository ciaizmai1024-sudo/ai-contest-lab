import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from portal.app.services import course_materials as m


class CourseMaterialsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = self.temp.name

    def test_student_and_teacher_visibility_are_separate(self):
        public = m.save(self.root, 'day01-numpy-v1', io.BytesIO(b'%PDF-1.4\n%%EOF'), '公开.pdf', 'student', 'teacher')
        private = m.save(self.root, 'day01-numpy-v1', io.BytesIO(b'%PDF-1.4\n%%EOF'), '教师.pdf', 'teacher', 'teacher')
        self.assertEqual([x['id'] for x in m.list_for(self.root, 'day01-numpy-v1')], [public['id']])
        self.assertEqual({x['id'] for x in m.list_for(self.root, 'day01-numpy-v1', True)}, {public['id'], private['id']})
        self.assertEqual(m.get(self.root, 'day01-numpy-v1', public['id'])[0]['name'], '公开.pdf')
        self.assertIsNone(m.get(self.root, 'day01-numpy-v1', '../' + private['id']))

    def test_invalid_or_oversize_data_is_rejected(self):
        for content, name in [(b'not pdf', 'x.pdf'), (b'not zip', 'x.pptx'), (b'a', 'x.html')]:
            with self.assertRaises(m.MaterialError):
                m.save(self.root, 'day01-numpy-v1', io.BytesIO(content), name, 'student', 'teacher')
        with self.assertRaises(m.MaterialError):
            m.save(self.root, '../bad', io.BytesIO(b'%PDF-1.4'), 'x.pdf', 'student', 'teacher')
        with self.assertRaises(m.MaterialError):
            m.save(self.root, 'day01-numpy-v1', io.BytesIO(b'%PDF-1.4' + b'x' * m.MAX_BYTES), 'x.pdf', 'student', 'teacher')
        self.assertEqual(m.list_for(self.root, 'day01-numpy-v1', True), [])

    def test_pptx_structure_and_hash(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as z:
            z.writestr('[Content_Types].xml', '<Types/>')
            z.writestr('ppt/presentation.xml', '<presentation/>')
        data.seek(0)
        meta = m.save(self.root, 'day01-numpy-v1', data, 'lesson.pptx', 'student', 'teacher')
        self.assertEqual(meta['type'], 'pptx')
        self.assertEqual(len(meta['sha256']), 64)
        self.assertTrue(m.get(self.root, 'day01-numpy-v1', meta['id'])[1].is_file())


if __name__ == '__main__':
    unittest.main()
