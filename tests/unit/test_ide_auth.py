import unittest

from portal.app.services import ide_auth


class User:
    def __init__(self, active=True, gated=False, role="student"):
        self.active, self.must_change_password, self.role = active, gated, role


def stub_identityTable(**by_token):
    """Replace the hub call: token -> identity dict (or None / raise HubUnavailable)."""
    calls = []

    def lookup(hub_api, token):
        calls.append(token)
        value = by_token.get(token)
        if isinstance(value, str):            # a string means "raise this error"
            raise ide_auth.HubUnavailable(value)
        return value
    return lookup, calls


STU = {"name": "stu01", "admin": False}


class TokenHeaderTests(unittest.TestCase):
    def test_authorization_schemes(self):
        for header in ("Bearer abcdefghijklmnop", "token abcdefghijklmnop",
                       "Jupyter abcdefghijklmnop", "abcdefghijklmnop"):
            self.assertEqual(ide_auth.client_token({"authorization": header}),
                             "abcdefghijklmnop", header)

    def test_legacy_and_query_headers(self):
        self.assertEqual(ide_auth.client_token({"access-token": "abcdefghijklmnop"}),
                         "abcdefghijklmnop")
        self.assertEqual(ide_auth.client_token({"x-query-token": "abcdefghijklmnop"}),
                         "abcdefghijklmnop")
        # the Authorization header wins over a query token
        self.assertEqual(ide_auth.client_token({"authorization": "Bearer aaaabbbbccccdddd",
                                                "x-query-token": "eeeeffffgggghhhh"}),
                         "aaaabbbbccccdddd")

    def test_query_token_is_read_out_of_the_original_uri(self):
        # an auth_request subrequest has no query string of its own, so nginx forwards the whole
        # original request URI and the portal finds the token there
        self.assertEqual(ide_auth.client_token(
            {"x-original-path": "/hub/api/user?token=abcdefghijklmnop"}), "abcdefghijklmnop")
        self.assertEqual(ide_auth.client_token(
            {"x-original-path": "/user/x/lab?a=1&token=zzzzyyyyxxxxwwww"}), "zzzzyyyyxxxxwwww")
        self.assertEqual(ide_auth.client_token(
            {"x-original-path": "/user/x/lab?a=1&token=ab%20cd"}), "ab cd")
        self.assertIsNone(ide_auth.client_token({"x-original-path": "/user/x/lab?a=1"}))

    def test_url_tokens_are_marked_as_such(self):
        # the endpoint refuses source == "query": a URL token would sit in every proxy log
        self.assertEqual(ide_auth.client_token_source({"authorization": "token abcdefghijklmnop"}),
                         ("header", "abcdefghijklmnop"))
        self.assertEqual(ide_auth.client_token_source(
            {"x-original-path": "/hub/api/user?token=abcdefghijklmnop"}),
            ("query", "abcdefghijklmnop"))
        self.assertEqual(ide_auth.client_token_source({}), (None, None))

    def test_garbage_is_not_a_credential(self):
        for headers in ({}, {"authorization": "Bearer"}, {"authorization": "Bearer a b"},
                        {"authorization": "Basic dXNlcjpwdw=="}):
            self.assertIsNone(ide_auth.client_token(headers))


class DecideTests(unittest.TestCase):
    def setUp(self):
        self._real = ide_auth._identity_lookup
        ide_auth.clear_cache()

    def tearDown(self):
        ide_auth._identity_lookup = self._real
        ide_auth.clear_cache()

    def run_case(self, path, token="tok-enough-letters", method="GET", identity=STU,
                 user=User(), enabled=True):
        lookup, calls = stub_identityTable(**{token: identity})
        ide_auth._identity_lookup = lookup
        return ide_auth.decide(path, method, token, "http://hub/hub/api",
                               lambda name: user, enabled), calls

    def test_disabled_globally_never_reaches_the_hub(self):
        (status, reason, _), calls = self.run_case("/user/stu01/lab", enabled=False)
        self.assertEqual((status, reason), (403, "IDE_DISABLED"))
        self.assertEqual(calls, [])

    def test_wellformed_own_server_token_is_allowed(self):
        (status, reason, name), calls = self.run_case("/user/stu01/lab/tree/x.ipynb")
        self.assertEqual((status, reason, name), (200, "", "stu01"))
        self.assertEqual(calls, ["tok-enough-letters"])

    def test_bad_token_shape_never_reaches_the_hub(self):
        seen = []
        for bad in ("", "short", "with space in it!!!", "x" * 600, "带中文token值"):
            (status, reason, _), calls = self.run_case("/user/stu01/lab", token=bad)
            self.assertEqual((status, reason), (401, "TOKEN_FORMAT"), bad)
            seen += calls
        self.assertEqual(seen, [])

    def test_unknown_token_is_401_not_anonymous(self):
        (status, reason, _), _ = self.run_case("/user/stu01/lab", identity=None)
        self.assertEqual((status, reason), (401, "TOKEN_INVALID"))

    def test_hub_down_fails_closed(self):
        (status, reason, _), _ = self.run_case("/user/stu01/lab", identity="timeout")
        self.assertEqual((status, reason), (503, "HUB_UNAVAILABLE"))

    def test_admin_token_rejected(self):
        (status, reason, _), _ = self.run_case("/user/stu01/lab", identity={"name": "admin1",
                                                                           "admin": True})
        self.assertEqual((status, reason), (403, "ADMIN_TOKEN"))

    def test_disabled_and_password_gated_accounts_rejected(self):
        for user, expected in ((User(active=False), "ACCOUNT_DISABLED"),
                               (User(gated=True), "PASSWORD_GATE"),
                               (User(active=False, gated=True), "ACCOUNT_DISABLED")):
            (status, reason, _), _ = self.run_case("/user/stu01/lab", user=user)
            self.assertEqual((status, reason), (403, expected))

    def test_lookup_returns_no_portal_account(self):
        # a hub user that the portal does not know (deleted account) is rejected
        (status, reason, _), _ = self.run_case("/user/stu01/lab", user=None)
        self.assertEqual((status, reason), (403, "ACCOUNT_DISABLED"))

    def test_another_students_server_is_rejected(self):
        for path in ("/user/stu02/lab", "/user/stu02/api/contents", "/hub/user/stu02/lab"):
            (status, reason, _), _ = self.run_case(path)
            self.assertEqual((status, reason), (403, "CROSS_USER"), path)

    def test_own_hub_identity_allowed_read_only(self):
        for path in ("/hub/api", "/hub/api/user", "/hub/api/user/token", "/hub/api/users/stu01",
                     "/hub/api/users/stu01/servers", "/hub/api/users/stu01/servers/lab"):
            (status, reason, _), _ = self.run_case(path)
            self.assertEqual((status, reason), (200, ""), path)

    def test_admin_or_foreign_hub_api_rejected(self):
        for path in ("/hub/api/users", "/hub/api/users/stu02", "/hub/api/users/stu02/servers",
                     "/hub/api/admin/users", "/hub/api/services", "/hub/api/spec.yaml",
                     "/hub/api/users/stu01/tokens/abc", "/hub/api/users/stu02/server"):
            (status, reason, _), _ = self.run_case(path)
            self.assertEqual(reason, "SCOPE_DENIED", path)

    def test_token_may_start_and_stop_its_own_server(self):
        # VS Code/PyCharm (and the hub UI with a browser session) need this; it only ever acts on
        # the caller's own server, so it cannot be used against another student
        for method in ("POST", "DELETE"):
            self.assertEqual(self.run_case("/hub/api/users/stu01/server", method=method)[0][:2],
                             (200, ""), method)
        # only the bare /server endpoint; the hub does not accept writes on its sub-paths anyway
        self.assertEqual(self.run_case("/hub/api/users/stu01/servers/lab", method="POST")[0][:2],
                         (403, "METHOD_DENIED"))

    def test_token_may_not_mint_tokens_or_write_anywhere_else(self):
        for path in ("/hub/api/users/stu01/tokens", "/hub/api/user", "/hub/api/users/stu01/servers"):
            for method in ("POST", "DELETE", "PATCH"):
                self.assertEqual(self.run_case(path, method=method)[0][:2],
                                 (403, "METHOD_DENIED"), f"{method} {path}")
        # a write on somebody else's path never even reaches the method rule
        for method in ("POST", "DELETE", "PUT"):
            self.assertEqual(self.run_case("/hub/api/users/stu02/server", method=method)[0][:2],
                             (403, "SCOPE_DENIED"), method)

    def test_jupyter_api_mutations_are_allowed_on_own_server(self):
        for path, method in (("/user/stu01/api/contents/x.ipynb", "PUT"),
                             ("/user/stu01/api/kernels", "POST"),
                             ("/user/stu01/api/kernels/abc", "DELETE")):
            (status, reason, _), _ = self.run_case(path, method=method)
            self.assertEqual((status, reason), (200, ""), f"{method} {path}")

    def test_lookups_are_cached_briefly(self):
        calls = []

        class Resp:
            def __enter__(self): return self
            def __exit__(self, *exc): return False
            def read(self):
                return b'{"kind": "user", "name": "stu01", "admin": false}'

        def fake_urlopen(request, timeout=None):
            calls.append(request.full_url)
            return Resp()

        real, ide_auth.urllib.request.urlopen = ide_auth.urllib.request.urlopen, fake_urlopen
        try:
            for path in ("/user/stu01/api/contents", "/user/stu01/api/kernels",
                         "/user/stu01/lab", "/hub/api/user"):
                status = ide_auth.decide(path, "GET", "tok-enough-letters", "http://hub/hub/api",
                                         lambda name: User(), True)[0]
                self.assertEqual(status, 200, path)
        finally:
            ide_auth.urllib.request.urlopen = real
        self.assertEqual(calls, ["http://hub/hub/api/user"],
                         "the short cache must absorb one page worth of requests")


if __name__ == "__main__":
    unittest.main()
