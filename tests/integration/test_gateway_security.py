"""Single sign-on security: the hub must trust identity only from the nginx gateway.
Run: sg docker -c "python3 -m unittest -v tests/integration/test_gateway_security.py"
"""
import http.client
import os
import re
import sys
import unittest
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_phase1 as t  # noqa: E402
import test_unified_env as u  # noqa: E402


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def raw_get(url, headers=None):
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(urllib.request.Request(url, headers=headers or {}), timeout=20) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")


class GatewaySecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Self-contained: create/reset the student used below (other suites may have removed it).
        t.sh("docker compose exec -T portal python -m app.cli add-user --username itest_a --name 测试A "
             "--password-file -", check=False, input_text=t.PW + "\n")
        t.sh("docker compose exec -T portal python -m app.cli set-password --username itest_a "
             "--password-file -", input_text=t.PW + "\n")

    def test_01_anonymous_hub_redirects_to_portal_login(self):
        code, headers, _ = raw_get(t.BASE + "/hub/")
        self.assertEqual(code, 302)
        self.assertIn("/?next=/hub/", headers.get("Location", ""))

    def test_02_forged_identity_header_anonymous_is_ignored(self):
        code, headers, _ = raw_get(t.BASE + "/hub/login", {"X-Remote-User": "itest_b"})
        self.assertEqual(code, 302)
        self.assertIn("/?next=/hub/", headers.get("Location", ""))
        self.assertFalse(any("jupyterhub" in k.lower() and "cookie" in v.lower()
                             for k, v in headers.items() if k.lower() == "set-cookie"))

    def test_03_logged_in_student_cannot_impersonate_another(self):
        op, _, code, _, body = t.Phase1().hub_login("itest_a")
        self.assertEqual(code, 200, body[:200])
        # Client-supplied identity headers are overwritten by nginx with the portal identity.
        req = urllib.request.Request(t.BASE + "/hub/api/user",
                                     headers={"X-Remote-User": "itest_b", "X-Gateway-Token": "guess"})
        with op.open(req, timeout=20) as r:
            import json
            name = json.loads(r.read().decode())["name"]
        self.assertEqual(name, "itest_a")

    def test_04_direct_hub_access_with_wrong_or_no_token_is_refused(self):
        """Simulates a notebook container talking to the hub network port directly."""
        cid = t.sh("docker compose ps -q jupyterhub").stdout.strip()
        script = (
            "import http.client,json\n"
            "def go(h):\n"
            "  c=http.client.HTTPConnection('127.0.0.1',8000,timeout=10)\n"
            "  c.request('GET','/hub/login',headers=h)\n"
            "  r=c.getresponse(); return r.status, r.getheader('Location'), r.getheader('Set-Cookie')\n"
            "print(json.dumps({'none':go({'X-Remote-User':'itest_b'}),\n"
            "                  'wrong':go({'X-Remote-User':'itest_b','X-Gateway-Token':'guess'})}))\n")
        out = t.sh(f"docker exec -i {cid} python -", input_text=script).stdout
        import json
        res = json.loads(out.strip().splitlines()[-1])
        for key in ("none", "wrong"):
            status, location, cookie = res[key]
            self.assertIn(status, (302, 303), key)
            self.assertNotIn("hub", (location or "").lower().replace("/hub/login", ""), key)
            self.assertIsNone(cookie, f"{key}: hub must not set a login cookie")

    def test_06_portal_logout_ends_notebook_access(self):
        op = u.spawn("itest_a")  # logged in through the portal and notebook running
        with op.open(t.BASE + "/user/itest_a/api/status", timeout=30) as r:
            self.assertEqual(r.status, 200)  # logged in: notebook reachable
        with op.open(t.BASE + "/", timeout=20) as r:
            csrf = re.search(r'name="csrf" value="([^"]+)"', r.read().decode()).group(1)
        form_post_logout = urllib.request.Request(
            t.BASE + "/logout", data=urllib.parse.urlencode({"csrf": csrf}).encode())
        op.open(form_post_logout, timeout=20).read()
        # the same hub cookie must no longer open the notebook
        code, headers, _ = raw_get(t.BASE + "/user/itest_a/api/status")
        self.assertNotEqual(code, 200)
        self.assertIn(code, (302, 303, 401, 403))

    def test_05_hub_has_no_password_form_for_students(self):
        code, _, body = raw_get(t.BASE + "/hub/login")
        self.assertNotIn('name="password"', body)


if __name__ == "__main__":
    unittest.main()
