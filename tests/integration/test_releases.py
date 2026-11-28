"""Training release delivery + answer isolation. Run:
  sg docker -c "python3 -m unittest -v tests/integration/test_releases.py"
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_phase1 as t  # noqa: E402
import test_unified_env as u  # noqa: E402

M3_DIR = os.path.join(t.DATA, "users", u.CPU_STU, "学生组样题", "模块三_银行卡号识别")


class Releases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        u.prepare()
        # Start from a known state: stop the server, remove only this release folder from the
        # test student's work dir (root-owned leftovers are removed with a throwaway container),
        # then let the hub deliver the release again.
        if t.container_for(u.CPU_STU):
            t.stop_via_hub(u.CPU_STU)
        user_dir = os.path.join(t.DATA, "users", u.CPU_STU)
        t.sh(f"docker run --rm -v '{user_dir}':/x python:3.11-slim-bookworm "
             f"rm -rf '/x/学生组样题'")
        u.spawn(u.CPU_STU)

    def test_01_module3_student_release_delivered(self):
        self.assertTrue(os.path.isfile(os.path.join(M3_DIR, "模块三_银行卡号识别_学生版.ipynb")))
        self.assertTrue(os.path.isfile(os.path.join(M3_DIR, "data", "card_demo_01.png")))
        self.assertTrue(os.path.isfile(os.path.join(M3_DIR, "data", "digits_template.png")))
        self.assertTrue(os.path.isfile(os.path.join(M3_DIR, ".seeded_sample-student-m3-v1")))

    def test_02_release_not_overwritten_when_student_edits(self):
        path = os.path.join(M3_DIR, "模块三_银行卡号识别_学生版.ipynb")
        with open(path, "a", encoding="utf-8") as f:
            f.write("\n")
        marker = os.path.join(M3_DIR, "my_note.txt")
        with open(marker, "w") as f:
            f.write("mine\n")
        # Self-heal: an EDITED file is never overwritten, but a DELETED course file is re-added at
        # the next delivery (students can always get the course back; teacher answers stay outside).
        victim = os.path.join(M3_DIR, "data", "digits_template.png")
        src = os.path.join(t.ROOT, "curriculum", "releases", "sample-student-m3-v1", "data", "digits_template.png")
        try:
            os.remove(victim)
            u.spawn(u.CPU_STU)
            self.assertTrue(os.path.exists(marker), "student's own file must survive")
            self.assertTrue(os.path.exists(victim), "a deleted course file is re-added (self-heal)")
            import hashlib
            self.assertEqual(hashlib.sha256(open(victim, 'rb').read()).hexdigest(),
                             hashlib.sha256(open(src, 'rb').read()).hexdigest())
            # an edited course file is NOT reverted
            edited = os.path.join(M3_DIR, "README.md")
            with open(edited, "a", encoding="utf-8") as f:
                f.write("\nstudent note\n")
            before = open(edited, encoding="utf-8").read()
            u.spawn(u.CPU_STU)
            self.assertEqual(open(edited, encoding="utf-8").read(), before,
                             "student edits must never be reverted")
        finally:
            import shutil
            if not os.path.exists(victim):
                shutil.copy2(src, victim)  # restore for later tests

    def test_05_module1_student_release_delivered(self):
        m1 = os.path.join(t.DATA, "users", u.CPU_STU, "学生组样题", "模块一_电信客户流失分析")
        self.assertTrue(os.path.isfile(os.path.join(m1, "模块一_电信客户流失分析_学生版.ipynb")))
        self.assertTrue(os.path.isfile(os.path.join(m1, "WA_Fn-UseC_-Telco-Customer-Churn.csv")))
        self.assertTrue(os.path.isfile(os.path.join(m1, "README.md")))

    def test_06_module1_quality_gate_in_container(self):
        rel = os.path.join(t.ROOT, "curriculum", "releases", "sample-student-m1-v1")
        teach = os.path.join(t.ROOT, "teacher_resources", "sample-student-m1-v1")
        cmd = ("docker run --rm -v {root}:/work -w /work -u 1000 ai-contest-notebook:stable "
               "python tools/check_notebooks.py --student '{s}' --teacher '{tc}' --blanks 53").format(
            root=t.ROOT,
            s=os.path.relpath(os.path.join(rel, "模块一_电信客户流失分析_学生版.ipynb"), t.ROOT),
            tc=os.path.relpath(os.path.join(teach, "模块一_电信客户流失分析_教师答案.ipynb"), t.ROOT))
        r = t.sh(cmd, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("PASS"), 6, r.stdout)

    def test_03_teacher_answers_not_in_hub_image_or_student_folder(self):
        out = t.sh("docker run --rm --entrypoint sh ai-contest-hub:dev -c "
                   "\"find /srv/hub -iname '*教师*' -o -iname '*answer*' -o -iname '*rubric*' | head -5\"").stdout
        self.assertEqual(out.strip(), "", f"teacher material in hub image: {out}")
        leaks = t.sh(f"find '{os.path.join(t.DATA, 'users', u.CPU_STU)}' -iname '*教师*' -o -iname '*答案*'").stdout
        self.assertEqual(leaks.strip(), "")
        self.assertEqual(t.sh(f"python3 {os.path.join(t.ROOT, 'tools', 'check_release_leak.py')}",
                              check=False).returncode, 0)

    def test_04_student_notebook_checks_pass_in_container(self):
        # Runs the full quality gate (fill blanks, run, compare) inside the notebook image.
        rel = os.path.join(t.ROOT, "curriculum", "releases", "sample-student-m3-v1")
        teach = os.path.join(t.ROOT, "teacher_resources", "sample-student-m3-v1")
        cmd = ("docker run --rm -v {root}:/work -w /work -u 1000 ai-contest-notebook:stable "
               "python tools/check_notebooks.py --student '{s}' --teacher '{tc}' --blanks 8").format(
            root=t.ROOT,
            s=os.path.relpath(os.path.join(rel, "模块三_银行卡号识别_学生版.ipynb"), t.ROOT),
            tc=os.path.relpath(os.path.join(teach, "模块三_银行卡号识别_教师答案.ipynb"), t.ROOT))
        r = t.sh(cmd, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("PASS"), 6, r.stdout)


if __name__ == "__main__":
    unittest.main()
