import unittest
from portal.app.security import ROLES, LEARNER_ROLES
from portal.app.services.course_access import visible_courses
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[2]


class WorkerAccountTests(unittest.TestCase):
    def test_worker_is_an_assignable_learner_role(self):
        self.assertIn('worker', ROLES)
        self.assertIn('worker', LEARNER_ROLES)

    def test_worker_only_sees_worker_tagged_courses(self):
        courses = [
            {'release_id': 'student', 'groups': ['student']},
            {'release_id': 'worker', 'groups': ['worker']},
            {'release_id': 'shared', 'groups': ['student', 'worker']},
            {'release_id': 'legacy-student'},
        ]
        self.assertEqual([c['release_id'] for c in visible_courses(courses, 'worker')], ['worker', 'shared'])

    def test_student_cannot_see_worker_only_releases(self):
        courses = [{'release_id': 'student'}, {'release_id': 'worker', 'groups': ['worker']}]
        self.assertEqual([c['release_id'] for c in visible_courses(courses, 'student')], ['student'])

    def test_teacher_can_review_all_groups(self):
        courses = [{'release_id': 'student'}, {'release_id': 'worker', 'groups': ['worker']}]
        self.assertEqual(len(visible_courses(courses, 'teacher')), 2)

    def test_worker_track_covers_three_taskbook_modules(self):
        entries = json.loads((ROOT / 'curriculum/manifest.json').read_text(encoding='utf-8'))['releases']
        worker = [e for e in entries if 'worker' in e.get('groups', [])]
        self.assertEqual({e['module'] for e in worker}, {'module1', 'module2', 'module3'})
        self.assertTrue(all(e.get('quality_gates', [{}])[0].get('result') == 'UNVERIFIED' for e in worker))
        self.assertTrue(all(e.get('checksum', {}).get('value') for e in worker))
        for entry in worker:
            for notebook in entry['notebooks']:
                path = ROOT / 'curriculum/releases' / entry['release_id'] / notebook
                data = json.loads(path.read_text(encoding='utf-8'))
                self.assertTrue(data['cells'])
                self.assertTrue(all(cell.get('id') for cell in data['cells']))

if __name__ == '__main__':
    unittest.main()
