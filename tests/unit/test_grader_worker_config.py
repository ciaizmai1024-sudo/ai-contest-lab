import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

class GraderWorkerConfigTests(unittest.TestCase):
    def test_worker_is_a_separate_restricted_service_without_docker_socket(self):
        compose=(ROOT/'docker-compose.yml').read_text(encoding='utf-8')
        start=compose.index('  notebook_grader:')
        end=compose.index('  jupyterhub:',start)
        worker=compose[start:end]
        self.assertNotIn('/var/run/docker.sock',worker)
        self.assertIn('user: "10001:1000"',worker)
        self.assertIn('read_only: true',worker)
        self.assertIn('cap_drop: [ALL]',worker)
        self.assertIn('no-new-privileges:true',worker)
        self.assertIn('pids_limit: 128',worker)
        self.assertIn('mem_limit: 512m',worker)
        self.assertRegex(worker,r'\$\{DATA_DIR\}/users:[^\n]+:ro')
        self.assertIn('./teacher_resources/grading:/srv/private-rubrics:ro',worker)

    def test_teacher_answers_are_excluded_from_docker_build_context(self):
        ignored=(ROOT/'.dockerignore').read_text(encoding='utf-8')
        self.assertIn('teacher_resources',ignored)

if __name__=='__main__':unittest.main()
