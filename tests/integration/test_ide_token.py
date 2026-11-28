"""End-to-end checks for external IDE access (VS Code / PyCharm / REST style) through nginx.

Everything here is the real stack: nginx -> portal /internal/notebook-auth -> JupyterHub token
verification -> the student's own notebook container. Nothing is mocked. Real IDE clients
(PyCharm / VS Code) are driven separately by hand and reported separately.
"""
import base64
import http.cookiejar
import json
import re
import secrets
import socket
import subprocess
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

BASE = 'http://127.0.0.1'
PASSWORD = 'Ide-Token-2026!'
PORTAL = 'ai-contest-lab-portal-1'
LOGIN_TEXT = '登录'.encode()


def docker(*args, input_text=None, check=True):
    return subprocess.run(['docker', *args], input=input_text, text=True,
                          capture_output=True, timeout=180, check=check)


def add_user(name, role='student'):
    docker('exec', '-i', PORTAL, 'python', '-m', 'app.cli', 'add-user', '--username', name,
           '--role', role, '--password-file', '-', input_text=PASSWORD + '\n')


def delete_user(name):
    docker('exec', '-i', PORTAL, 'python', '-m', 'app.cli', 'delete-user', '--username', name,
           input_text='y\n', check=False)


def set_flags(name, **flags):
    """Flip portal account flags directly (the teacher UI does the same thing)."""
    body = '\n'.join(f'u.{key} = {value!r}' for key, value in flags.items())
    docker('exec', PORTAL, 'python', '-c',
           'from app.db import SessionLocal\n'
           'from app import models\n'
           'from sqlalchemy import select\n'
           'db = SessionLocal()\n'
           f"u = db.scalar(select(models.User).where(models.User.username == '{name}'))\n"
           f'{body}\n'
           'db.commit()\n')


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Browser:
    """A logged-in portal session that also holds a JupyterHub login cookie."""

    def __init__(self, username):
        self.username = username
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.nr_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar),
                                                 NoRedirect())
        self.xsrf = None

    def request(self, path, data=None, headers=None, method=None):
        req = urllib.request.Request(BASE + path, data=data, headers=headers or {},
                                     method=method or ('POST' if data is not None else 'GET'))
        try:
            with self.op.open(req, timeout=180) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def location(self, path, headers=None):
        """Fetch without following redirects; returns (status, Location header)."""
        req = urllib.request.Request(BASE + path, headers=headers or {})
        try:
            with self.nr_op.open(req, timeout=60) as r:
                return r.status, r.headers.get('Location', '')
        except urllib.error.HTTPError as e:
            return e.code, e.headers.get('Location', '')

    def json(self, path, **kw):
        code, body = self.request(path, **kw)
        return code, (json.loads(body.decode()) if body.startswith(b'{') else body)

    def login(self):
        _, body = self.request('/')
        csrf = re.search(rb'name="csrf" value="([^"]+)"', body).group(1).decode()
        code, body = self.request('/login', urllib.parse.urlencode(
            {'username': self.username, 'password': PASSWORD, 'csrf': csrf,
             'next': '/student/'}).encode())
        assert code == 200 and LOGIN_TEXT not in body[-2000:], f'login failed {code}'
        code, _ = self.request('/hub/')            # establish the hub login cookie
        assert code == 200, f'hub page {code}'
        for cookie in self.jar:
            if cookie.name == '_xsrf':
                self.xsrf = cookie.value
        assert self.xsrf, 'no xsrf cookie from the hub'

    def create_token(self, scopes, note='ide', expires_in=3600):
        body = {'note': note, 'expires_in': expires_in}
        if scopes is not None:                # omitted means: give the hub's own default scopes
            body['scopes'] = scopes
        code, body = self.request(f'/hub/api/users/{self.username}/tokens', json.dumps(body).encode(),
            {'Content-Type': 'application/json', 'X-XSRFToken': self.xsrf,
             'Referer': BASE + '/hub/token'})
        assert code == 201, f'token create {code}: {body[:300]!r}'
        return json.loads(body)

    def headers(self, token):
        return {'Authorization': 'token ' + token}


class RawWebSocket:
    """Minimal WebSocket client: proves the gateway proxies an upgrade authenticated by token."""

    def connect(self, path, headers):
        sock = socket.create_connection(('127.0.0.1', 80), timeout=30)
        key = base64.b64encode(secrets.token_bytes(16)).decode()
        request = (f'GET {path} HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: websocket\r\n'
                   f'Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n'
                   f'Sec-WebSocket-Version: 13\r\n')
        for name, value in headers.items():
            request += f'{name}: {value}\r\n'
        sock.sendall((request + '\r\n').encode())
        reader = sock.makefile('rb')
        status = reader.readline().decode().strip()
        head = [status]
        while True:
            line = reader.readline()
            if line in (b'\r\n', b'\n', b''):
                break
            head.append(line.decode().strip())
        return sock, reader, head

    @staticmethod
    def send_text(sock, text):
        payload = text.encode()
        mask = secrets.token_bytes(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        if len(payload) < 126:
            head = bytes([0x81, 0x80 | len(payload)])
        elif len(payload) < 65536:
            head = bytes([0x81, 0xFE]) + len(payload).to_bytes(2, 'big')
        else:
            head = bytes([0x81, 0xFF]) + len(payload).to_bytes(8, 'big')
        sock.sendall(head + mask + masked)

    @staticmethod
    def read_frame(reader):
        first = reader.read(1)
        if not first:
            return None
        length = reader.read(1)[0] & 0x7F
        if length == 126:
            length = int.from_bytes(reader.read(2), 'big')
        elif length == 127:
            length = int.from_bytes(reader.read(8), 'big')
        return first[0], reader.read(length)


class IdeTokenAccess(unittest.TestCase):
    def setUp(self):
        suffix = secrets.token_hex(3)
        self.a, self.b = 'ide' + suffix, 'id2' + suffix
        add_user(self.a)
        add_user(self.b)

    def tearDown(self):
        for name in (self.a, self.b):
            # free the host memory the test used; the idle culler is not a cleanup strategy
            subprocess.run(['docker', 'stop', f'nb-{name}'], capture_output=True, timeout=120)
            delete_user(name)

    def wait_server(self, browser, timeout=240):
        """Start the notebook the way a student does (one click on 实验环境) and wait until the
        Jupyter API answers. The /hub/ entry is what hands the browser the single-user cookie;
        the browser re-requests it while the spawn-pending page polls, so we do the same."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            browser.request(f'/hub/user/{browser.username}/lab')
            code, _ = browser.request(f'/user/{browser.username}/api/status')
            if code == 200:
                return True
            time.sleep(5)
        return False

    def test_native_token_reaches_own_server_only(self):
        student, other, anonymous = Browser(self.a), Browser(self.b), Browser('nobody')
        student.login()
        other.login()

        issued = student.create_token([f'access:servers!user={self.a}'])
        token, token_id = issued['token'], issued['id']
        self.assertTrue(len(token) > 16)

        # 1. the hub recognises its own token, and the gateway let the request through
        code, body = student.request('/hub/api/user', headers=student.headers(token))
        self.assertEqual(code, 200, body[:200])
        self.assertEqual(json.loads(body)['name'], self.a)
        # a client with nothing but the token (no portal cookie at all)
        code, body = anonymous.request('/hub/api/user', headers=student.headers(token))
        self.assertEqual(code, 200, body[:200])

        # 2. unknown token -> 401 JSON, never an HTML login page, never anonymous access
        bad = 'deadbeefdeadbeefdeadbeefdeadbeef'
        code, body = anonymous.request('/hub/api/user', headers={'Authorization': 'token ' + bad})
        self.assertEqual(code, 401)
        self.assertIn(b'Token', body)
        self.assertNotIn(b'<form', body)
        self.assertEqual(anonymous.request(f'/user/{self.a}/api/contents',
                                           headers={'Authorization': 'token ' + bad})[0], 401)

        # 3. minting a new token with an IDE token is refused: a stolen IDE token must not be able
        # to hand itself a wider or longer lived token
        code, body = anonymous.request(f'/hub/api/users/{self.a}/tokens', b'{}', dict(
            student.headers(token), **{'Content-Type': 'application/json'}), method='POST')
        self.assertEqual(code, 403, body[:200])
        self.assertIn(b'METHOD_DENIED', body)

        # 3b. starting and stopping one's own notebook server is allowed, because that is exactly
        # what VS Code and PyCharm do; the hub still decides through the token's own scopes
        # the hub only hands out scopes it already holds; 'default' is what a student token
        # gets, and that is exactly the set VS Code / PyCharm need
        runner = student.create_token(None, note='start-stop')['token']
        self.assertTrue(self.wait_server(student), 'the notebook did not come up in the browser')
        code, before = student.json(f'/hub/api/users/{self.a}')
        self.assertEqual(code, 200)
        self.assertTrue(before.get('server'), 'the notebook should be running at this point')
        code, body = anonymous.request(f'/hub/api/users/{self.a}/server', b'',
                                       student.headers(runner), method='DELETE')
        self.assertIn(code, (200, 202, 204), f'stopping the own server was refused: {body[:200]!r}')
        gone = time.time() + 120
        while time.time() < gone:
            code, _ = anonymous.request(f'/user/{self.a}/api/status', b'', student.headers(runner))
            if code != 200:
                break
            time.sleep(3)
        self.assertNotEqual(code, 200, 'the token stop did not reach the hub')
        code, body = anonymous.request(f'/hub/api/users/{self.a}/server', b'{}', dict(
            student.headers(runner), **{'Content-Type': 'application/json'}), method='POST')
        self.assertIn(code, (200, 201, 202), f'starting the own server was refused: {body[:200]!r}')
        self.assertTrue(self.wait_server(student), 'the token could not bring the server back up')
        # another student's server stays out of reach for this token
        code, body = anonymous.request(f'/hub/api/users/{self.b}/server', b'',
                                       student.headers(runner), method='DELETE')
        self.assertEqual(code, 403, body[:200])
        self.assertIn(b'SCOPE_DENIED', body)

        # 4. another student's hub model is not readable with this token
        code, body = anonymous.request(f'/hub/api/users/{self.b}', headers=student.headers(token))
        self.assertEqual(code, 403)
        self.assertIn(b'SCOPE_DENIED', body)

        # 5. the browser path is unchanged
        code, _ = student.request('/student/')
        self.assertEqual(code, 200)

        # 6. start the notebook the normal way (browser), then use the token like an IDE does
        self.assertTrue(self.wait_server(student), 'notebook server did not come up')
        code, body = anonymous.request(f'/user/{self.a}/api/contents', headers=student.headers(token))
        self.assertEqual(code, 200, body[:300])
        self.assertEqual(json.loads(body).get('path'), '')

        payload = json.dumps({'type': 'file', 'format': 'text',
                              'content': 'print(1)  # written over the token\n'}).encode()
        code, body = anonymous.request(f'/user/{self.a}/api/contents/ide_probe.py', payload,
                                       dict(student.headers(token),
                                            **{'Content-Type': 'application/json'}), method='PUT')
        self.assertIn(code, (200, 201), body[:300])
        code, body = student.request(f'/user/{self.a}/api/contents/ide_probe.py')
        self.assertEqual(code, 200)
        self.assertIn('print(1)', json.loads(body)['content'])

        # 7. A's token must not reach B's server, while B's own session keeps working. On /user/
        # a portal denial is answered by nginx itself (status 403); the machine readable reason
        # lands in the gateway access log and the portal audit trail, so a 403 that JupyterLab
        # produced on its own is never rewritten by us.
        self.assertTrue(self.wait_server(other), 'second notebook did not come up')
        for path in (f'/user/{self.b}/api/contents', f'/user/{self.b}/api/status'):
            code, body = anonymous.request(path, headers=student.headers(token))
            self.assertEqual(code, 403, f'{path}: {body[:200]!r}')
        denied = subprocess.run(['docker', 'logs', '--since', '90s', 'ai-contest-lab-nginx-1'],
                                capture_output=True).stdout.decode('utf-8', 'replace')
        self.assertIn(f'/user/{self.b}/api/contents', denied)
        self.assertIn('deny=CROSS_USER', denied, 'the gateway log must say why the token failed')
        self.assertEqual(other.request(f'/user/{self.b}/api/contents')[0], 200)

        # 8. WebSocket kernel channel authenticated by the token header
        code, body = anonymous.request(f'/user/{self.a}/api/kernels', b'{}',
                                       dict(student.headers(token),
                                            **{'Content-Type': 'application/json'}), method='POST')
        self.assertEqual(code, 201, body[:300])
        kernel = json.loads(body)['id']
        ws = RawWebSocket()
        # jupyter-server's kernel channel endpoint is .../channels (that is what JupyterLab uses)
        sock, reader, head = ws.connect(f'/user/{self.a}/api/kernels/{kernel}/channels',
                                        student.headers(token))
        try:
            self.assertIn('101', head[0], head)
            ws.send_text(sock, json.dumps({
                'header': {'msg_id': 'p1', 'session': 's1', 'msg_type': 'kernel_info_request',
                           'version': '5.3'},
                'parent_header': {}, 'metadata': {}, 'content': {}}))
            seen = []
            for _ in range(30):          # a starting kernel first emits a stream of status frames
                frame = ws.read_frame(reader)
                if not frame:
                    break
                seen.append(frame[1].decode('utf-8', 'replace'))
                if any('kernel_info_reply' in s for s in seen):
                    break
            self.assertTrue(any('kernel_info_reply' in s for s in seen),
                            f'no kernel_info_reply among {len(seen)} frames')
        finally:
            sock.close()
        anonymous.request(f'/user/{self.a}/api/kernels/{kernel}', method='DELETE',
                          headers=student.headers(token))

        # 9. a token in the query string is refused on purpose (it would end up in proxy logs and
        # JupyterHub 6 rejects URL tokens anyway), and it never reaches a log in clear text
        code, body = anonymous.request(f'/hub/api/user?token={token}')
        self.assertEqual(code, 401, body[:200])
        self.assertIn(b'URL_TOKEN_DENIED', body)
        self.assertIn('Authorization', body.decode('utf8', 'replace'))
        window = ['--since', '90s']
        logs = subprocess.run(['docker', 'logs'] + window + ['ai-contest-lab-nginx-1'],
                              capture_output=True).stdout
        self.assertNotIn(token.encode(), logs, 'raw token written to the nginx access log')
        self.assertIn(b'token=[hidden]', logs, 'the URL query must be masked in the log line')
        self.assertIn(b'GET /hub/api/user?token=[hidden]" 401', logs)
        hub_log = subprocess.run(['docker', 'logs'] + window + ['ai-contest-lab-jupyterhub-1'],
                                 capture_output=True).stdout
        self.assertNotIn(token.encode(), hub_log, 'raw token written to the hub log')
        portal_log = subprocess.run(['docker', 'logs'] + window + [PORTAL],
                                    capture_output=True).stdout
        self.assertNotIn(token.encode(), portal_log, 'raw token written to the portal log')

        # 10. revoking the token kills new requests once the short cache window passes
        code, body = student.request(f'/hub/api/users/{self.a}/tokens/{token_id}', b'',
                                     {'X-XSRFToken': student.xsrf, 'Referer': BASE + '/hub/token'},
                                     method='DELETE')
        self.assertIn(code, (200, 204), f'token revoke {code}: {body[:200]!r}')
        time.sleep(6)
        code, body = anonymous.request('/hub/api/user', headers=student.headers(token))
        self.assertEqual(code, 401, body[:200])

        # 11. the student's own notebook server is reachable in the browser as before
        self.assertEqual(student.request(f'/user/{self.a}/api/status')[0], 200)

    def test_disabled_and_password_gated_accounts_lose_token_access(self):
        student, anonymous = Browser(self.a), Browser('nobody')
        student.login()
        token = student.create_token([f'access:servers!user={self.a}'], note='gate')['token']

        set_flags(self.a, active=False)
        code, body = anonymous.request('/hub/api/user', headers=student.headers(token))
        self.assertEqual(code, 403, body[:200])
        self.assertIn(b'ACCOUNT_DISABLED', body)
        code, body = anonymous.request(f'/user/{self.a}/api/contents', headers=student.headers(token))
        self.assertEqual(code, 403, body[:200])
        self.assertNotIn(b'"name"', body)     # not a directory listing: access was refused
        # the browser session is closed too, and the portal shows the login page again
        self.assertEqual(student.location('/hub/api/user')[0], 302)
        code, body = student.request('/student/')
        self.assertIn(LOGIN_TEXT, body)
        set_flags(self.a, active=True)
        code, body = anonymous.request('/hub/api/user', headers=student.headers(token))
        self.assertEqual(code, 200, body[:200])

        set_flags(self.a, must_change_password=True)
        code, body = anonymous.request('/hub/api/user', headers=student.headers(token))
        self.assertEqual(code, 403, body[:200])
        self.assertIn(b'PASSWORD_GATE', body)
        code, location = student.location('/hub/user/%s/lab' % self.a)
        self.assertEqual(code, 302)
        self.assertTrue(location.startswith('/'), location)   # sent to the portal, not into the lab
        self.assertEqual(student.request('/student/')[0], 200)  # portal still usable
        set_flags(self.a, must_change_password=False)

        # an account the portal deleted: the hub token is still alive, the portal is not
        delete_user(self.a)
        code, body = anonymous.request('/hub/api/user', headers=student.headers(token))
        self.assertEqual(code, 403, body[:200])
        self.assertIn(b'ACCOUNT_DISABLED', body)

    def test_client_supplied_identity_headers_cannot_forge_anything(self):
        student, other = Browser(self.a), Browser(self.b)
        student.login()
        other.login()
        forged = {'X-Portal-User': other.username, 'X-Portal-Role': 'teacher',
                  'X-Portal-GPU': '1', 'X-Remote-User': other.username,
                  'X-Gateway-Token': 'guessed'}
        code, body = student.request('/hub/', headers=forged)
        self.assertEqual(code, 200)
        self.assertNotIn(other.username.encode(), body)     # the hub still sees the real user
        self.assertIn(student.username.encode(), body)
        # a fake header alone is not a session
        anonymous = Browser('nobody')
        self.assertEqual(anonymous.location('/hub/', headers=forged)[0], 302)
        self.assertEqual(anonymous.location(f'/user/{self.a}/api/contents', headers=forged)[0], 302)


if __name__ == '__main__':
    unittest.main(verbosity=2)
