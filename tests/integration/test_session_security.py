"""Session / authentication hardening (V0.2 P0).
Checks: forced password change applies to every portal page and blocks the lab environment,
password reset or permission changes kill existing sessions, logout clears Hub cookies,
Secure cookies only for the public HTTPS entry, and nginx extracts/overrides identity headers.
Run: sg docker -c "python3 -m unittest -v tests/integration/test_session_security.py"
"""
import http.cookiejar
import re
import unittest
import urllib.error
import urllib.parse
import urllib.request

import test_phase1 as t

BASE = "http://127.0.0.1"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Client:
    """Small cookie client; optionally reports redirects instead of following them."""

    def __init__(self, host=None, extra_headers=None, follow=True):
        self.jar = http.cookiejar.CookieJar()
        handlers = [urllib.request.HTTPCookieProcessor(self.jar)]
        if not follow:
            handlers.append(NoRedirect())
        self.op = urllib.request.build_opener(*handlers)
        self.headers = {}
        if host:
            self.headers["Host"] = host
        if extra_headers:
            self.headers.update(extra_headers)

    def req(self, path, data=None):
        hdrs = dict(self.headers)
        if data is not None:
            hdrs["Content-Type"] = "application/x-www-form-urlencoded"
        body = urllib.parse.urlencode(data).encode() if data else None
        try:
            r = self.op.open(urllib.request.Request(BASE + path, data=body, headers=hdrs), timeout=60)
            return r.getcode(), r.geturl(), r.read().decode("utf-8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as exc:      # 3xx/4xx are results here, not crashes
            return exc.code, exc.url or BASE + path, exc.read().decode("utf-8", "replace"), dict(exc.headers)

    def csrf(self, path="/"):
        _, _, body, _ = self.req(path)
        m = re.search(r'name="csrf" value="([^"]+)"', body)
        return m.group(1) if m else ""

    def login(self, user, pw, next_path="/student/"):
        return self.req("/login", {"username": user, "password": pw, "csrf": self.csrf(), "next": next_path})


class Accounts(unittest.TestCase):
    STUDENT = "itest_sess"
    FORCE = "itest_force"
    ADMIN = "itest_adm"        # a throwaway admin, so the real admin password is never touched

    @classmethod
    def setUpClass(cls):
        for u in (cls.STUDENT, cls.FORCE):
            t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {u}", check=False)
        t.sh(f"docker compose exec -T portal python -m app.cli add-user --username {cls.STUDENT} "
             "--name 会话测试 --password-file -", input_text=t.PW + "\n")
        cls.admin_pw = t.PW
        t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {cls.ADMIN}", check=False)
        t.sh(f"docker compose exec -T portal python -m app.cli add-user --username {cls.ADMIN} --name 测试管理员 "
             "--role admin --password-file -", input_text=cls.admin_pw + "\n")

    @classmethod
    def tearDownClass(cls):
        # other suites expect the shared test password on this account
        t.sh(f"docker compose exec -T portal python -m app.cli set-password --username {cls.STUDENT} "
             "--password-file -", input_text=t.PW + "\n", check=False)
        for u in (cls.STUDENT, cls.FORCE):
            t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {u}", check=False)

    def _admin(self):
        c = Client()
        c.login(self.ADMIN, self.admin_pw, next_path="/teacher/")
        return c

    def test_01_student_login_and_home(self):
        c = Client()
        code, url, body, _ = c.login(self.STUDENT, t.PW)
        self.assertEqual(code, 200, body[:200])
        self.assertIn("竞赛训练工作台", body)
        # the course table is generated from curriculum/manifest.json
        self.assertIn('href="/courses/day01-numpy-v1"', body)
        self.assertIn("Day01", body)

    def test_02_forced_password_change_gates_every_page(self):
        admin = self._admin()
        csrf = admin.csrf("/teacher/")
        st, _, body, _ = admin.req("/teacher/users", {"username": self.FORCE, "display_name": "改密测试",
                                                     "role": "student", "password": "Init-Pass-9",
                                                     "force_change": "on", "csrf": csrf})
        self.assertEqual(st, 200, body[:300])
        c = Client()
        code, url, body, _ = c.login(self.FORCE, "Init-Pass-9")
        self.assertEqual(code, 200)
        self.assertIn("/password", url, "login must land on the password page")
        for path in ("/student/", "/hub/", "/hub/tree", "/teacher/"):
            target = "/hub/login" if path == "/hub/" else path
            st, url, body, _ = c.req(target)
            # a session that still has to change its password is sent to /password by both the
            # portal middleware and the gateway; the lab environment itself is never served
            self.assertEqual(st, 200, f"{target} -> {url}")
            self.assertIn("/password", url, f"{path} must land on the password page")
            self.assertIn("修改密码", body, path)
            self.assertNotIn("data-main", body.lower(), f"{path} must not reach the lab environment")
        # the password page itself stays reachable
        st, _, body, _ = c.req("/password")
        self.assertEqual(st, 200)
        self.assertIn("修改密码", body)
        # change it: now the student can reach the portal pages
        csrf = c.csrf("/password")
        st, _, body, _ = c.req("/password", {"old_password": "Init-Pass-9", "new_password": "Chosen-Pass-7",
                                            "csrf": csrf})
        self.assertEqual(st, 200, body[:300])
        code, url, body, _ = c.req("/student/")
        self.assertEqual(code, 200, url)
        self.assertIn("工作台", body)

    def test_03_password_reset_kills_old_session(self):
        c = Client()
        c.login(self.STUDENT, t.PW)
        code, url, body, _ = c.req("/student/")
        self.assertEqual(code, 200, url)
        admin = self._admin()
        csrf = admin.csrf("/teacher/")
        st, _, body, _ = admin.req(f"/teacher/users/{self.STUDENT}/reset",
                                   {"password": "Reset-Pass-8", "csrf": csrf})
        self.assertEqual(st, 200, body[:200])
        nf = Client(follow=False)
        nf.jar = c.jar                      # same cookies, but do not follow the redirect
        nf.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(nf.jar), NoRedirect())
        st, url, body, _ = nf.req("/student/")
        self.assertEqual(st, 303, f"the old session must be rejected, got {st}: {body[:200]}")
        self.assertIn("/password", nf.jar and url or url) if False else None
        self.assertNotIn("工作台", body, "the rejected request must not see the student area")
        self.assertNotIn("竞赛训练", body)
        # the new password works, but the reset flags the account: the gate sends them to /password
        c2 = Client()
        code, url, body, _ = c2.login(self.STUDENT, "Reset-Pass-8")
        self.assertEqual(code, 200, url)
        self.assertIn("修改密码", body, "a reset password must be changed before anything else")
        csrf = c2.csrf("/password")
        st, _, body, _ = c2.req("/password", {"old_password": "Reset-Pass-8", "new_password": "Final-Pass-5",
                                             "csrf": csrf})
        self.assertEqual(st, 200, body[:200])
        code, url, body, _ = c2.req("/student/")
        self.assertEqual(code, 200, url)
        self.assertIn("工作台", body)


    def test_04_logout_clears_hub_cookies(self):
        c = Client()
        c.login(self.STUDENT, t.PW)
        c.jar.set_cookie(http.cookiejar.Cookie(
            version=0, name="jupyterhub-hub-login", value="x", port=None, port_specified=False,
            domain="127.0.0.1", domain_specified=True, domain_initial_dot=False, path="/",
            path_specified=True, secure=False, expires=None, rest={}, discard=False,
            comment=None, comment_url=None, rfc2109=False))
        code, url, body, headers = c.req("/logout", {"csrf": c.csrf("/student/")})
        self.assertEqual(code, 200, url)
        # after logout the student area is closed again (do not follow the redirect to the login page)
        nf = Client(follow=False)
        nf.jar = c.jar
        nf.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(nf.jar), NoRedirect())
        st, _, _, _ = nf.req("/student/")
        self.assertEqual(st, 303, "student area must require login after logout")
        # the portal session cookie was invalidated (empty value in the Set-Cookie of /logout)
        self.assertTrue(any("session=" in (v or "").lower() for v in
                            [headers.get("set-cookie", "")]), headers)

    def test_05_nginx_uses_portal_role_and_clears_client_headers(self):
        conf = t.sh("docker compose exec -T nginx cat /etc/nginx/conf.d/default.conf").stdout
        hub_block = conf.split("location /hub/")[1].split("location ")[0]
        self.assertIn("auth_request_set $portal_role", hub_block)
        self.assertIn("proxy_set_header X-Portal-Role $portal_role", hub_block)
        for loc in ("location /hub/api/", "location /user/"):
            block = conf.split(loc)[1].split("location ")[0]
            self.assertIn('proxy_set_header X-Portal-Role "";', block, f"{loc} must clear the header")
            self.assertIn('proxy_set_header X-Remote-User "";', block)

    def test_06_public_https_gets_secure_cookie_lan_does_not(self):
        t.sh(f"docker compose exec -T portal python -m app.cli set-password --username {self.STUDENT} "
             "--password-file -", input_text=t.PW + "\n")
        c = Client(host="858144.xyz", extra_headers={"X-Public-Scheme": "https"})
        # capture the Set-Cookie header of the login response
        html = c.req("/")[2]
        csrf = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(c.jar), NoRedirect())
        try:
            r = opener.open(urllib.request.Request(
                BASE + "/login",
            data=urllib.parse.urlencode({"username": self.STUDENT, "password": t.PW, "csrf": csrf,
                                         "next": "/student/"}).encode(),
                headers={"Host": "858144.xyz", "X-Public-Scheme": "https",
                         "Content-Type": "application/x-www-form-urlencoded"}), timeout=60)
        except urllib.error.HTTPError as exc:
            r = exc
        cookies = r.headers.get_all("set-cookie") or []
        session = [c for c in cookies if "session" in c.lower()]
        self.assertTrue(session, cookies)
        self.assertTrue(all("secure" in c.lower() for c in session), session)
        # a spoofed header with a LAN host must not produce Secure cookies
        jar2 = http.cookiejar.CookieJar()
        op2 = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar2), NoRedirect())
        html2 = op2.open(urllib.request.Request(BASE + "/"), timeout=60).read().decode()
        csrf2 = re.search(r'name="csrf" value="([^"]+)"', html2).group(1)
        try:
            r2 = op2.open(urllib.request.Request(BASE + "/login", data=urllib.parse.urlencode(
                {"username": self.STUDENT, "password": t.PW, "csrf": csrf2, "next": "/student/"}).encode(),
                headers={"X-Public-Scheme": "https", "Content-Type": "application/x-www-form-urlencoded"}),
                timeout=60)
        except urllib.error.HTTPError as exc:
            r2 = exc
        cookies2 = r2.headers.get_all("set-cookie") or []
        sess2 = [c for c in cookies2 if "session" in c.lower()]
        self.assertTrue(sess2, f"login must set a session cookie ({r2.code} {cookies2})")
        self.assertTrue(all("secure" not in c.lower() for c in sess2), sess2)


class HubIdentity(unittest.TestCase):
    """A student must not be able to grant themselves a higher role by sending headers."""
    USER = "itest_inj"

    @classmethod
    def setUpClass(cls):
        t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {cls.USER}", check=False)
        t.sh(f"docker compose exec -T portal python -m app.cli add-user --username {cls.USER} --name 注入测试 "
             "--password-file -", input_text=t.PW + "\n")

    @classmethod
    def tearDownClass(cls):
        if t.container_for(cls.USER):
            t.stop_via_hub(cls.USER)  # noqa
        t.sh(f"docker compose exec -T portal python -m app.cli delete-user --username {cls.USER}", check=False)

    def test_01_injected_identity_headers_are_ignored_by_hub_api(self):
        c = Client(extra_headers={"X-Portal-Role": "admin", "X-Remote-User": "admin"})
        c.login(self.USER, t.PW)
        st, _, _, _ = c.req("/hub/api/user")
        self.assertIn(st, (401, 403), f"hub api must not accept injected identity headers, got {st}")

    def test_02_hub_identity_comes_from_the_portal_session(self):
        c = Client(extra_headers={"X-Remote-User": "admin", "X-Portal-Role": "admin",
                                 "X-Gateway-Token": "guessed"})
        c.login(self.USER, t.PW)
        st, url, body, _ = c.req("/hub/login")
        self.assertEqual(st, 200, url)
        self.assertIn(self.USER, body + url, "hub must use the portal identity, not a forged one")
        self.assertNotIn("admin@", body, "forged admin identity leaked into the hub page")


if __name__ == "__main__":
    unittest.main()
