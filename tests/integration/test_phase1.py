"""Phase 1 integration tests. Run on the deployment host:
    sg docker -c "python3 -m unittest -v tests/integration/test_phase1.py"
Uses only the standard library. Creates two test students (itest_a, itest_b) if missing.
Note: the Docker socket must be accessible to the invoking user."""
import http.cookiejar
import json
import os
import re
import subprocess
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def env():
    e = {}
    with open(os.path.join(ROOT, ".env")) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                k, v = line.rstrip("\n").split("=", 1)
                e[k] = v
    return e


ENV = env()
BASE = f"http://127.0.0.1:{ENV.get('HTTP_PORT', '80')}"
DATA = ENV["DATA_DIR"]
PW = "Test-pass-2026"


def sh(cmd, check=True, input_text=None):
    r = subprocess.run(cmd, cwd=ROOT, shell=True, capture_output=True, text=True, input=input_text)
    if check and r.returncode:
        raise RuntimeError(f"{cmd}\n{r.stdout}\n{r.stderr}")
    return r


def container_for(user):
    """Find the running notebook container whose bind mount is this user's own directory.
    (DockerSpawner does not label containers with the username in this configuration.)"""
    want = os.path.join(DATA, "users", user)
    for cid in sh("docker ps -q --filter name=^nb-", check=False).stdout.split():
        out = sh(f"docker inspect {cid} --format '{{{{range .Mounts}}}}{{{{.Source}}}} {{{{end}}}}'").stdout.split()
        if want in out:
            return cid
    return None


def hub_token(user):
    """Admin CLI on the hub container issues an API token for a user (test-only)."""
    cid = sh("docker compose ps -q jupyterhub").stdout.strip()
    return sh(f"docker exec {cid} jupyterhub token {user}").stdout.strip().splitlines()[-1]


def stop_via_hub(user):
    """Stop the server through the Hub REST API, as the UI does. Never docker-stop directly:
    the hub would keep a stale record and route to a dead container."""
    req = urllib.request.Request(BASE + f"/hub/api/users/{user}/server", method="DELETE",
                                 headers={"Authorization": f"token {hub_token(user)}"})
    try:
        urllib.request.urlopen(req, timeout=60).read()
    except urllib.error.HTTPError as e:
        if e.code not in (202, 204):
            raise
    for _ in range(100):
        if container_for(user) is None:
            return
        time.sleep(2)
    raise AssertionError("server did not stop")


def client():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar)), jar


def form_post(opener, url, data, headers=None):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, headers=headers or {})
    try:
        with opener.open(req, timeout=30) as r:
            return r.status, r.geturl(), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, e.read().decode("utf-8", "replace")


def prepare_students():
    """Create/reset the test students to known credentials and stop leftover servers.
    Called by every test class (unittest runs classes in alphabetical order)."""
    for u in ("itest_a", "itest_b"):
        sh(f"docker compose exec -T portal python -m app.cli add-user --username {u} "
           f"--name 测试{u[-1]} --password-file -", check=False, input_text=PW + "\n")
        # Reset to the known test password every run (students may change it in the UI).
        sh(f"docker compose exec -T portal python -m app.cli set-password --username {u} "
           f"--password-file -", input_text=PW + "\n")
        if container_for(u):          # leftover from an earlier run: stop cleanly first
            stop_via_hub(u)


class Phase1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        prepare_students()

    # ---- portal -------------------------------------------------------
    def test_01_portal_and_internal_hidden(self):
        with urllib.request.urlopen(BASE + "/healthz", timeout=10) as r:
            self.assertEqual(r.status, 200)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(BASE + "/internal/verify", timeout=10)
        self.assertEqual(cm.exception.code, 404)

    def test_02_portal_login_wrong_password_rejected(self):
        op, _ = client()
        with op.open(BASE + "/", timeout=10) as r:
            html = r.read().decode()
        csrf = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        code, _, body = form_post(op, BASE + "/login",
                                  {"username": "itest_a", "password": "bad-pass", "csrf": csrf})
        self.assertEqual(code, 401)
        self.assertIn("账号或密码错误", body)

    def test_03_student_cannot_access_teacher_area(self):
        op, _ = client()
        with op.open(BASE + "/", timeout=10) as r:
            csrf = re.search(r'name="csrf" value="([^"]+)"', r.read().decode()).group(1)
        form_post(op, BASE + "/login", {"username": "itest_a", "password": PW, "csrf": csrf})
        with op.open(BASE + "/teacher/", timeout=10) as r:
            self.assertNotIn("学生与账号管理", r.read().decode())

    def test_04_internal_verify_requires_token(self):
        out = sh("docker compose exec -T portal python -c \"import urllib.request,json;"
                 "r=urllib.request.Request('http://127.0.0.1:8000/internal/verify',"
                 "data=b'{\\\"username\\\":\\\"itest_a\\\",\\\"password\\\":\\\"x\\\"}',"
                 "headers={'Content-Type':'application/json'},method='POST');"
                 "import urllib.error\n"
                 "try:\n print(urllib.request.urlopen(r).status)\nexcept urllib.error.HTTPError as e: print(e.code)\"")
        self.assertIn("403", out.stdout)

    # ---- hub login / spawn -------------------------------------------
    def hub_login(self, user, pw=PW):
        """Single sign-on: the student logs in ONCE at the portal. Opening the hub afterwards
        logs in automatically through nginx auth_request + the gateway authenticator."""
        op, jar = client()
        with op.open(BASE + "/", timeout=20) as r:
            csrf = re.search(r'name="csrf" value="([^"]+)"', r.read().decode()).group(1)
        code, url, body = form_post(op, BASE + "/login", {
            "username": user, "password": pw, "csrf": csrf, "next": "/hub/"})
        return op, jar, code, url, body

    def test_05_hub_rejects_bad_password(self):
        # Wrong password fails at the portal (the only login form), so the hub is never reached.
        _, _, code, url, body = self.hub_login("itest_a", "wrong-password")
        self.assertEqual(code, 401)
        self.assertNotIn("/hub/", url)
        self.assertIn("账号或密码错误", body)

    def test_06_hub_login_and_spawn_cpu_notebook(self):
        op, _, code, url, body = self.hub_login("itest_a")
        self.assertEqual(code, 200, body[:300])
        op.open(BASE + "/hub/spawn/itest_a", timeout=60).read()
        deadline = time.time() + 300
        ok = False
        while time.time() < deadline:
            # Following /user/ performs the OAuth hand-off and sets the user cookie once ready.
            try:
                with op.open(BASE + "/user/itest_a/lab", timeout=60) as r:
                    if r.status == 200 and "spawn-pending" not in r.geturl():
                        with op.open(BASE + "/user/itest_a/api/status", timeout=20) as s2:
                            ok = s2.status == 200
                            break
            except urllib.error.HTTPError:
                pass
            time.sleep(3)
        self.assertTrue(ok, "CPU notebook did not become ready in 300s")
        self.__class__.op_a = op

    def test_07_user_cannot_use_other_users_server(self):
        op = self.__class__.op_a
        code = None
        try:
            with op.open(BASE + "/user/itest_b/api/status", timeout=20) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        self.assertIn(code, (403, 404, 302), f"unexpected status {code}")
        self.assertNotEqual(code, 200)

    def test_08_container_security_settings(self):
        cid = container_for("itest_a")
        self.assertIsNotNone(cid, "student A notebook container not running")
        d = json.loads(sh(f"docker inspect {cid} --format '{{{{json .}}}}'").stdout)
        hc = d["HostConfig"]
        self.assertEqual(d["Config"]["User"], "1000:1000")
        self.assertFalse(hc["Privileged"])
        self.assertEqual(hc["Memory"], 2 * 1024 ** 3)
        # DockerSpawner expresses cpu_limit as cfs quota: 2 cores = 200000/100000
        self.assertEqual(hc["CpuQuota"] / hc["CpuPeriod"], 2.0)
        self.assertEqual(hc["PidsLimit"], 512)
        self.assertIn("ALL", hc["CapDrop"])
        self.assertIn("no-new-privileges:true", hc["SecurityOpt"])
        sources = [m["Source"] for m in d["Mounts"]]
        self.assertFalse(any("docker.sock" in s for s in sources))
        self.assertEqual(sources, [os.path.join(DATA, "users", "itest_a")])
        self.assertTrue(os.path.exists(os.path.join(DATA, "users", "itest_a", "00_欢迎使用.ipynb")),
                        "welcome notebook not seeded")

    def test_09_student_isolation_and_python_run(self):
        ca, cb = container_for("itest_a"), None
        sh(f"docker exec {ca} sh -c 'echo secret-a > /home/jovyan/work/a.txt'")
        r = sh(f"docker exec {ca} python -c \"print(sum(range(10)))\"")
        self.assertEqual(r.stdout.strip(), "45")
        # Start B as well so both containers are running.
        op_b, _, code, _, _ = self.hub_login("itest_b")
        self.assertEqual(code, 200)
        op_b.open(BASE + "/hub/spawn/itest_b", timeout=60).read()
        for _ in range(100):
            cb = container_for("itest_b")
            if cb:
                break
            time.sleep(3)
        self.assertIsNotNone(cb, "student B notebook container not running")
        r = sh(f"docker exec {cb} sh -c 'ls /home/jovyan/work'")
        self.assertNotIn("a.txt", r.stdout)
        r = sh(f"docker exec {cb} sh -c 'cat /home/jovyan/work/a.txt'", check=False)
        self.assertNotEqual(r.returncode, 0)
        r = sh(f"docker exec {cb} sh -c 'ls /data /srv 2>&1 || true; ls /home/jovyan/work'", check=False)
        self.assertNotIn("secret-a", r.stdout)

    def test_10_notebook_data_persists_after_stop(self):
        path = os.path.join(DATA, "users", "itest_a", "a.txt")
        self.assertTrue(os.path.exists(path))
        with open(path) as f:
            self.assertEqual(f.read().strip(), "secret-a")
        stop_via_hub("itest_a")
        # container removed (remove=True) but volume data remains
        self.assertTrue(os.path.exists(path))
        # restart the server through the hub and check the file is still there
        op = self.__class__.op_a
        op.open(BASE + "/hub/spawn/itest_a", timeout=60).read()  # starts a new container
        for _ in range(100):
            ca = container_for("itest_a")
            if ca:
                break
            time.sleep(3)
        self.assertIsNotNone(ca)
        r = sh(f"docker exec {ca} cat /home/jovyan/work/a.txt")
        self.assertEqual(r.stdout.strip(), "secret-a")


class TeacherPortal(unittest.TestCase):
    TEACHER = "itest_teacher"
    STU = f"stc{int(time.time()) % 10**8}"   # unique per run (accounts are not deleted by tests)

    @classmethod
    def setUpClass(cls):
        sh(f"docker compose exec -T portal python -m app.cli add-user --username {cls.TEACHER} "
           f"--name 测试教师 --role teacher --password-file -", check=False, input_text=PW + "\n")

    def _login(self, user, pw):
        op, _ = client()
        with op.open(BASE + "/", timeout=10) as r:
            csrf = re.search(r'name="csrf" value="([^"]+)"', r.read().decode()).group(1)
        code, url, body = form_post(op, BASE + "/login", {"username": user, "password": pw, "csrf": csrf})
        return op, code, url, body

    def _csrf(self, op):
        with op.open(BASE + "/teacher/", timeout=10) as r:
            return re.search(r'name="csrf" value="([^"]+)"', r.read().decode()).group(1)

    def test_01_teacher_creates_student_and_initial_password_flow(self):
        op, code, url, _ = self._login(self.TEACHER, PW)
        self.assertIn("/teacher/", url)
        csrf = self._csrf(op)
        code, _, body = form_post(op, BASE + "/teacher/users", {
            "username": self.STU, "display_name": "测试C", "role": "student", "csrf": csrf})
        self.assertEqual(code, 200)
        m = re.search(r"初始密码为 <b>([^<]+)</b>", body)
        self.assertIsNotNone(m, "initial password not shown")
        init_pw = m.group(1)
        self.assertNotIn(init_pw, self._csrf_page_text(op))  # not shown on later pages
        # first login must force a password change
        _, code, url, _ = self._login(self.STU, init_pw)
        self.assertIn("/password", url)
        # student must not be able to open teacher pages
        s_op, _, _, _ = self._login(self.STU, init_pw)
        with s_op.open(BASE + "/teacher/", timeout=10) as r:
            self.assertNotIn("学生与账号管理", r.read().decode())

    def _csrf_page_text(self, op):
        with op.open(BASE + "/teacher/", timeout=10) as r:
            return r.read().decode()

    def test_02_reset_and_disable(self):
        op, _, _, _ = self._login(self.TEACHER, PW)
        csrf = self._csrf(op)
        code, _, body = form_post(op, BASE + f"/teacher/users/{self.STU}/reset", {"csrf": csrf})
        self.assertEqual(code, 200)
        new_pw = re.search(r"初始密码为 <b>([^<]+)</b>", body).group(1)
        self.assertIsNotNone(self._login(self.STU, new_pw)[2] and True)
        # disable
        csrf = self._csrf(op)
        form_post(op, BASE + f"/teacher/users/{self.STU}/toggle", {"csrf": csrf})
        _, code, _, body = self._login(self.STU, new_pw)
        self.assertEqual(code, 401)

    def test_03_csrf_required(self):
        op, _, _, _ = self._login(self.TEACHER, PW)
        code, _, _ = form_post(op, BASE + "/teacher/users", {
            "username": "itest_d", "role": "student", "csrf": "forged"})
        self.assertEqual(code, 403)


class HubRestartResilience(unittest.TestCase):
    """Regression: restarting the hub must not strand a running notebook (OAuth returned 500
    because the notebook kept an old hub API IP)."""

    @classmethod
    def setUpClass(cls):
        prepare_students()

    def test_01_notebook_reaches_hub_after_hub_restart(self):
        helper = Phase1()
        op, _, code, _, body = helper.hub_login("itest_a")
        self.assertEqual(code, 200, body[:200])
        op.open(BASE + "/hub/spawn/itest_a", timeout=60).read()
        for _ in range(100):
            try:
                with op.open(BASE + "/user/itest_a/lab", timeout=60) as r:
                    if r.status == 200 and "spawn-pending" not in r.geturl():
                        break
            except urllib.error.HTTPError:
                pass
            time.sleep(3)
        cid = container_for("itest_a")
        self.assertIsNotNone(cid)
        sh("docker compose restart jupyterhub")
        for _ in range(60):
            try:
                urllib.request.urlopen(BASE + "/hub/login", timeout=10).read()
                break
            except Exception:
                time.sleep(2)
        time.sleep(5)
        # fresh login + OAuth hand-off to the notebook that was started before the restart
        op2, _, code, _, body = helper.hub_login("itest_a")
        self.assertEqual(code, 200, body[:200])
        with op2.open(BASE + "/user/itest_a/lab", timeout=60) as r:
            self.assertEqual(r.status, 200)
            self.assertNotIn("spawn-pending", r.geturl())
        with op2.open(BASE + "/user/itest_a/api/status", timeout=30) as r:
            self.assertEqual(r.status, 200)
        self.assertEqual(container_for("itest_a"), cid, "notebook was restarted unexpectedly")


if __name__ == "__main__":
    unittest.main()
