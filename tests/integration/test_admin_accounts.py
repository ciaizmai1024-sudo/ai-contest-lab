"""Admin account management through the portal web UI. Run:
  sg docker -c "python3 -m unittest -v tests/integration/test_admin_accounts.py"
The admin password is read from data/secrets/initial_admin.txt (never printed)."""
import http.cookiejar
import os
import re
import subprocess
import sys
import unittest
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_phase1 as t  # noqa: E402

ADMIN_PW_FILE = os.path.join(t.ROOT, "data", "secrets", "initial_admin.txt")
TEACH = "adm_tch_t"
STU = "adm_stu_t"
WORKER = "adm_wkr_t"
PW_W = "WorkerPw-2026"
PW_T = "TeachPw-2026"
PW_S = "StudentPw-2026"


def session(user, pw):
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    csrf = re.search(r'name="csrf" value="([^"]+)"', op.open(t.BASE + "/", timeout=20).read().decode()).group(1)
    try:
        r = op.open(urllib.request.Request(t.BASE + "/login", data=urllib.parse.urlencode(
            {"username": user, "password": pw, "csrf": csrf, "next": "/teacher/"}).encode()), timeout=30)
        return op, r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return op, e.code, e.read().decode("utf-8", "replace")


def csrf_of(op):
    html = op.open(t.BASE + "/teacher/", timeout=20).read().decode()
    return re.search(r'name="csrf" value="([^"]+)"', html).group(1)


def get_status(op, url):
    try:
        with op.open(url, timeout=20) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def post(op, path, data):
    body = urllib.parse.urlencode(data).encode()
    try:
        with op.open(urllib.request.Request(t.BASE + path, data=body), timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def db_user(name):
    out = t.sh(f"docker compose exec -T portal python -c \"from app.db import SessionLocal\nfrom app import models\n"
               f"from sqlalchemy import select\nwith SessionLocal() as db:\n"
               f"    u=db.scalar(select(models.User).where(models.User.username=='{name}'))\n"
               f"    print('' if u is None else f'{{u.role}}|{{u.gpu_allowed}}|{{u.active}}|{{u.id}}')\"",
               check=False).stdout.strip().splitlines()
    return out[-1] if out else ""


class AdminAccounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.admin_pw = open(ADMIN_PW_FILE).read().strip()
        t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {TEACH}", check=False)
        t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {STU}", check=False)
        cls.admin, st, _ = session("admin", cls.admin_pw)
        assert st == 200, "admin login failed"

    @classmethod
    def tearDownClass(cls):
        for name in (TEACH, STU, WORKER, "adm_del_t", "adm_dt_t", "adm_dt2_t", "adm_pw_t", "adm_ext_t"):
            t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {name}", check=False)

    def test_01_admin_creates_teacher_with_chosen_password(self):
        st, body = post(self.admin, "/teacher/users", {
            "username": TEACH, "display_name": "测试教师", "role": "teacher", "password": PW_T,
            "csrf": csrf_of(self.admin)})
        self.assertEqual(st, 200, body[:200])
        self.assertIn(f"已创建教师账号 {TEACH}", body)
        self.assertNotIn(PW_T, body, "chosen password must not be echoed back")
        self.assertTrue(db_user(TEACH).startswith("teacher|False|True"))
        _, st, _ = session(TEACH, PW_T)
        self.assertEqual(st, 200)

    def test_02_admin_creates_student_with_chosen_password_and_gpu(self):
        st, body = post(self.admin, "/teacher/users", {
            "username": STU, "display_name": "测试学生", "role": "student", "password": PW_S,
            "gpu": "1", "csrf": csrf_of(self.admin)})
        self.assertEqual(st, 200, body[:200])
        self.assertTrue(db_user(STU).startswith("student|True|True"))
        op, st, _ = session(STU, PW_S)
        self.assertEqual(st, 200)

    def test_03_teacher_can_create_worker_with_worker_only_curriculum(self):
        teacher, st, _ = session(TEACH, PW_T)
        self.assertEqual(st, 200)
        st, body = post(teacher, "/teacher/users", {"username": WORKER, "display_name": "职工组选手",
            "role": "worker", "password": PW_W, "csrf": csrf_of(teacher)})
        self.assertEqual(st, 200, body[:300])
        self.assertIn("职工组选手", body)
        self.assertTrue(db_user(WORKER).startswith("worker|False|True"))
        worker, st, _ = session(WORKER, PW_W)
        self.assertEqual(st, 200)
        home = worker.open(t.BASE + "/student/", timeout=20).read().decode("utf-8", "replace")
        self.assertIn("职工组训练工作台", home)
        self.assertIn("通信文本预处理", home)
        self.assertIn("垃圾短信分类", home)
        self.assertIn("职工组模块三", home)
        self.assertNotIn("学生组样题", home)
        catalog = worker.open(t.BASE + "/courses/", timeout=20).read().decode("utf-8", "replace")
        self.assertIn("职工组模块一", catalog)
        self.assertNotIn("NumPy 基础", catalog)
        st, _ = get_status(worker, t.BASE + "/courses/day01-numpy-v1")
        self.assertEqual(st, 404)

    def test_04_teacher_cannot_create_teacher_or_admin(self):
        teacher, st, _ = session(TEACH, PW_T)
        self.assertEqual(st, 200)
        st, _ = post(teacher, "/teacher/users", {"username": "adm_x_t", "role": "teacher",
                                                 "password": "Abcdefgh1", "csrf": csrf_of(teacher)})
        self.assertEqual(st, 403)
        st, _ = post(teacher, "/teacher/users", {"username": "adm_y_t", "role": "admin",
                                                 "password": "Abcdefgh1", "csrf": csrf_of(teacher)})
        self.assertEqual(st, 403)
        self.assertEqual(db_user("adm_x_t"), "")
        self.assertEqual(db_user("adm_y_t"), "")

    def test_04_teacher_cannot_reset_or_disable_admin(self):
        teacher, _, _ = session(TEACH, PW_T)
        st, _ = post(teacher, "/teacher/users/admin/reset", {"password": "Zzzzzzzz9", "csrf": csrf_of(teacher)})
        self.assertEqual(st, 403)
        st, _ = post(teacher, "/teacher/users/admin/permissions", {"role": "student", "active": "1",
                                                                  "csrf": csrf_of(teacher)})
        self.assertEqual(st, 403)
        self.assertTrue(db_user("admin").startswith("admin|"))
        self.assertEqual(db_user("admin").split("|")[2], "True")

    def test_05_admin_sets_permissions_of_student(self):
        st, body = post(self.admin, f"/teacher/users/{STU}/permissions", {
            "role": "student", "active": "1", "csrf": csrf_of(self.admin)})  # gpu unchecked
        self.assertEqual(st, 200, body[:200])
        self.assertTrue(db_user(STU).startswith("student|False|True"))
        st, _ = post(self.admin, f"/teacher/users/{STU}/permissions", {
            "role": "student", "gpu": "1", "active": "1", "csrf": csrf_of(self.admin)})
        self.assertTrue(db_user(STU).startswith("student|True|True"))

    def test_06_admin_promotes_and_disables_teacher(self):
        st, _ = post(self.admin, f"/teacher/users/{TEACH}/permissions", {
            "role": "admin", "active": "1", "csrf": csrf_of(self.admin)})
        self.assertEqual(st, 200)
        self.assertTrue(db_user(TEACH).startswith("admin|"))
        st, _ = post(self.admin, f"/teacher/users/{TEACH}/permissions", {
            "role": "teacher", "active": "1", "csrf": csrf_of(self.admin)})
        self.assertTrue(db_user(TEACH).startswith("teacher|"))
        st, _ = post(self.admin, f"/teacher/users/{TEACH}/permissions", {
            "role": "teacher", "csrf": csrf_of(self.admin)})  # active unchecked = disable
        self.assertEqual(db_user(TEACH).split("|")[2], "False")
        _, st, _ = session(TEACH, PW_T)
        self.assertEqual(st, 401)

    def test_07_admin_cannot_demote_or_disable_self(self):
        me = db_user("admin").split("|")[3]
        st, body = post(self.admin, "/teacher/users/admin/permissions", {
            "role": "teacher", "active": "1", "csrf": csrf_of(self.admin)})
        self.assertEqual(st, 400)
        self.assertIn("不能修改自己", body)
        self.assertTrue(db_user("admin").startswith("admin|"))

    def test_08_admin_resets_student_password_to_chosen_value(self):
        st, _ = post(self.admin, f"/teacher/users/{STU}/reset", {"password": "NewStudent-9", "csrf": csrf_of(self.admin)})
        self.assertEqual(st, 200)
        _, st, _ = session(STU, "NewStudent-9")
        self.assertEqual(st, 200)
        _, st, _ = session(STU, PW_S)
        self.assertEqual(st, 401)

    def test_09_weak_password_rejected(self):
        st, body = post(self.admin, "/teacher/users", {"username": "adm_weak_t", "role": "student",
                                                       "password": "short", "csrf": csrf_of(self.admin)})
        self.assertEqual(st, 400)
        self.assertIn("至少8位", body)
        self.assertEqual(db_user("adm_weak_t"), "")

    def test_10_admin_deletes_account_and_login_stops(self):
        post(self.admin, "/teacher/users", {"username": "adm_del_t", "role": "student",
                                            "password": "DelPw-2026", "csrf": csrf_of(self.admin)})
        self.assertTrue(db_user("adm_del_t").startswith("student|"))
        st, body = post(self.admin, "/teacher/users/adm_del_t/delete", {"csrf": csrf_of(self.admin)})
        self.assertEqual(st, 200, body[:200])
        self.assertIn("已删除账号 adm_del_t", body)
        self.assertEqual(db_user("adm_del_t"), "")
        _, st, _ = session("adm_del_t", "DelPw-2026")
        self.assertEqual(st, 401)

    def test_11_teacher_cannot_delete_teacher_or_admin(self):
        post(self.admin, "/teacher/users", {"username": "adm_dt_t", "role": "teacher",
                                            "password": PW_T, "csrf": csrf_of(self.admin)})
        post(self.admin, "/teacher/users", {"username": "adm_dt2_t", "role": "teacher",
                                            "password": PW_T, "csrf": csrf_of(self.admin)})
        t1, st, _ = session("adm_dt_t", PW_T)
        self.assertEqual(st, 200)
        st, _ = post(t1, "/teacher/users/adm_dt2_t/delete", {"csrf": csrf_of(t1)})
        self.assertEqual(st, 403)
        st, _ = post(t1, "/teacher/users/admin/delete", {"csrf": csrf_of(t1)})
        self.assertEqual(st, 403)
        self.assertNotEqual(db_user("adm_dt2_t"), "")
        self.assertTrue(db_user("admin").startswith("admin|"))

    def test_12_admin_cannot_delete_self(self):
        st, body = post(self.admin, "/teacher/users/admin/delete", {"csrf": csrf_of(self.admin)})
        self.assertEqual(st, 400)
        self.assertIn("不能删除当前登录的账号", body)
        self.assertTrue(db_user("admin").startswith("admin|"))

    def test_13_admin_changes_own_password(self):
        # Uses a temporary admin so the real admin password (kept in the protected file) stays valid.
        post(self.admin, "/teacher/users", {"username": "adm_pw_t", "role": "admin",
                                            "password": "OldPass-2026", "csrf": csrf_of(self.admin)})
        op, st, _ = session("adm_pw_t", "OldPass-2026")
        self.assertEqual(st, 200)
        st, body = post(op, "/password", {"old_password": "WrongOld-1", "new_password": "NewPass-2026",
                                          "csrf": csrf_of(op)})
        self.assertEqual(st, 400)
        self.assertIn("原密码错误", body)
        st, body = post(op, "/password", {"old_password": "OldPass-2026", "new_password": "NewPass-2026",
                                          "csrf": csrf_of(op)})
        self.assertEqual(st, 200)
        self.assertIn("密码已修改", body)
        _, st, _ = session("adm_pw_t", "OldPass-2026")
        self.assertEqual(st, 401)
        _, st, _ = session("adm_pw_t", "NewPass-2026")
        self.assertEqual(st, 200)

    def test_14_nav_has_change_password_link(self):
        html = self.admin.open(t.BASE + "/teacher/", timeout=20).read().decode()
        self.assertIn('href="/password"', html)


if __name__ == "__main__":
    unittest.main()
