"""Module-1 course delivery (Day01/Day02): a new student gets the lessons, exercises and tests,
never the teacher answers. Run: sg docker -c "python3 -m unittest -v tests/integration/test_course_day.py"
"""
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_phase1 as t  # noqa: E402
import test_unified_env as u  # noqa: E402

STU = "itest_day"
WORK = os.path.join(t.DATA, "users", STU, "模块一专项训练")
DAY1 = os.path.join(WORK, "Day01_NumPy")
DAY2 = os.path.join(WORK, "Day02_Pandas")
STUDENT_FILES = ["01_知识点讲解.ipynb", "03_代码填空.ipynb", "05_错误修复.ipynb",
                 "06_独立实训.ipynb", "07_限时测试.ipynb", "README.md", os.path.join("data", "day01_scores.csv")]


class CourseDelivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t.sh(f"docker compose exec -T portal python -m app.cli add-user --username {STU} --name 课程测试 "
             "--password-file -", check=False, input_text=t.PW + "\n")
        t.sh(f"docker compose exec -T portal python -m app.cli set-password --username {STU} "
             "--password-file -", input_text=t.PW + "\n")
        if t.container_for(STU):
            t.stop_via_hub(STU)
        # fresh delivery: remove this throwaway student's work folder (root-safe removal)
        t.sh(f"docker run --rm -v '{os.path.join(t.DATA, 'users', STU)}':/x python:3.11-slim-bookworm "
             "rm -rf '/x/模块一专项训练'", check=False)
        cls.op = u.spawn(STU)

    @classmethod
    def tearDownClass(cls):
        if t.container_for(STU):
            t.stop_via_hub(STU)
        t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {STU}", check=False)

    def test_01_day01_and_day02_delivered(self):
        for f in STUDENT_FILES:
            self.assertTrue(os.path.exists(os.path.join(DAY1, f)), f"Day01 missing {f}")
        for f in ["01_知识点讲解.ipynb", "03_代码填空.ipynb", "05_错误修复.ipynb", "06_独立实训.ipynb",
                  "07_限时测试.ipynb", "README.md", os.path.join("data", "day02_students.csv")]:
            self.assertTrue(os.path.exists(os.path.join(DAY2, f)), f"Day02 missing {f}")

    def test_02_no_teacher_material_in_student_workspace(self):
        out = subprocess.run(["find", os.path.join(t.DATA, "users", STU), "-iname", "*答案*", "-o",
                              "-iname", "*教师*", "-o", "-iname", "*演示*"], capture_output=True, text=True).stdout
        self.assertEqual(out.strip(), "", out)
        for d in (DAY1, DAY2):
            for name in os.listdir(d):
                self.assertNotIn("答案", name)

    def test_03_hub_image_has_no_teacher_material(self):
        out = t.sh("docker run --rm --entrypoint sh ai-contest-hub:dev -c "
                   "\"find /srv/hub -iname '*答案*' -o -iname '*教师演示*' | head -5\"").stdout
        self.assertEqual(out.strip(), "", out)

    def test_04_student_lesson_runs_in_container(self):
        # the lesson notebook is what the student opens first; it must run from a clean kernel
        r = t.sh(f"docker run --rm -v '{DAY1}':/work -w /work -u 1000 ai-contest-notebook:stable "
                 "python -c \"import nbclient,nbformat;nb=nbformat.read('01_知识点讲解.ipynb',as_version=4);"
                 "nbclient.NotebookClient(nb,timeout=300).execute();print('LESSON_OK')\"", check=False)
        self.assertIn("LESSON_OK", r.stdout, r.stderr[-500:])

    def test_05_release_leak_check(self):
        r = t.sh("python3 tools/check_course_release.py curriculum/releases/day01-numpy-v1 "
                 "teacher_resources/day01-numpy-v1 03_代码填空.ipynb 03_填空答案.ipynb 06_独立实训.ipynb "
                 "06_实训参考答案.ipynb 07_限时测试.ipynb 07_测试参考答案.ipynb", check=False)
        self.assertEqual(r.returncode, 0, r.stdout)


class LoginDelivery(unittest.TestCase):
    """A student who only logs in (no server start) must still receive the course folders."""
    NAME = "itest_login"

    @classmethod
    def setUpClass(cls):
        t.sh(f"docker compose exec -T portal python -m app.cli add-user --username {cls.NAME} --name 登录测试 "
             "--password-file -", check=False, input_text=t.PW + "\n")
        t.sh(f"docker compose exec -T portal python -m app.cli set-password --username {cls.NAME} "
             "--password-file -", input_text=t.PW + "\n")
        if t.container_for(cls.NAME):
            t.stop_via_hub(cls.NAME)
        t.sh(f"docker run --rm -v '{os.path.join(t.DATA, 'users')}':/x python:3.11-slim-bookworm "
             f"rm -rf '/x/{cls.NAME}'", check=False)

    @classmethod
    def tearDownClass(cls):
        if t.container_for(cls.NAME):
            t.stop_via_hub(cls.NAME)
        t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {cls.NAME}", check=False)

    def test_01_login_delivers_course(self):
        op, _, code, url, body = t.Phase1().hub_login(self.NAME)
        # The portal SSO callback may redirect straight to the newly spawned notebook. During
        # JupyterLab readiness the proxy legitimately returns 503; Nginx now shows a Chinese
        # auto-retry page. This test verifies login-time delivery, not that a fresh kernel is ready.
        self.assertIn(code, (200, 503), body[:300])
        if code == 503:
            self.assertIn("Notebook正在启动", body)
        work = os.path.join(t.DATA, "users", self.NAME, "模块一专项训练", "Day01_NumPy")
        self.assertTrue(os.path.isfile(os.path.join(work, "03_代码填空.ipynb")))
        # the folder must be writable by the notebook user (ownership fixed)
        owner = subprocess.run(["stat", "-c", "%u", os.path.join(t.DATA, "users", self.NAME,
                                                                  "模块一专项训练")],
                               capture_output=True, text=True).stdout.strip()
        self.assertEqual(owner, "1000")


if __name__ == "__main__":
    unittest.main()
