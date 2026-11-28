"""Portal material permissions end-to-end, using throwaway course attachments and test users."""
import http.cookiejar
import re
import secrets
import subprocess
import unittest
import urllib.error
import urllib.parse
import urllib.request

BASE = 'http://127.0.0.1'
RELEASE = 'day01-numpy-v1'
PASSWORD = 'Material-Testing-2026!'


def docker(*args, input_text=None):
    return subprocess.run(['docker', *args], input=input_text, text=True, capture_output=True, timeout=90, check=True)


class Browser:
    def __init__(self):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def request(self, path, data=None, headers=None):
        req = urllib.request.Request(BASE + path, data=data, headers=headers or {})
        try:
            with self.op.open(req, timeout=30) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def login(self, name):
        _, body = self.request('/')
        token = re.search(rb'name="csrf" value="([^"]+)"', body).group(1).decode()
        code, body = self.request('/login', urllib.parse.urlencode({'username': name, 'password': PASSWORD,
                                                                    'csrf': token}).encode())
        if code != 200:
            raise AssertionError(f'login failed: {code}')
        return token

    def upload(self, csrf, visibility, filename, payload):
        boundary = '----aclab' + secrets.token_hex(12)
        chunks = []
        for name, value in [('csrf', csrf), ('visibility', visibility)]:
            chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{filename}"\r\nContent-Type: application/pdf\r\n\r\n'.encode() + payload + b'\r\n')
        chunks.append(f'--{boundary}--\r\n'.encode())
        return self.request(f'/courses/{RELEASE}/materials', b''.join(chunks),
                            {'Content-Type': f'multipart/form-data; boundary={boundary}'})


class MaterialIntegration(unittest.TestCase):
    def test_recreated_username_cannot_see_previous_practice_feedback(self):
        name = 'itre' + secrets.token_hex(3)
        try:
            docker('exec', '-i', 'ai-contest-lab-portal-1', 'python', '-m', 'app.cli', 'add-user',
                   '--username', name, '--role', 'student', '--password-file', '-', input_text=PASSWORD + '\n')
            first = Browser(); first.login(name)
            _, page = first.request('/practice/np-01')
            csrf = re.search(rb'name="csrf" value="([^"]+)"', page).group(1).decode()
            payload = urllib.parse.urlencode({'csrf': csrf, 'answer': 'wrong-old-answer'}).encode()
            status, page = first.request('/practice/np-01', payload)
            self.assertEqual(status, 200)
            self.assertIn('不对'.encode(), page)
            docker('exec', 'ai-contest-lab-portal-1', 'python', '-m', 'app.cli', 'delete-user', '--username', name)
            docker('exec', '-i', 'ai-contest-lab-portal-1', 'python', '-m', 'app.cli', 'add-user',
                   '--username', name, '--role', 'student', '--password-file', '-', input_text=PASSWORD + '\n')
            second = Browser(); second.login(name)
            status, page = second.request('/practice/np-01')
            self.assertEqual(status, 200)
            self.assertNotIn('不对'.encode(), page)
            self.assertNotIn(b'wrong-old-answer', page)
            _, page = second.request('/practice/mistakes')
            self.assertNotIn(b'np-01', page)
            _, page = second.request('/review/')
            self.assertNotIn(b'np-01', page)
        finally:
            subprocess.run(['docker', 'exec', 'ai-contest-lab-portal-1', 'python', '-m', 'app.cli',
                            'delete-user', '--username', name], capture_output=True, timeout=30)

    def test_private_and_student_attachments(self):
        suffix = secrets.token_hex(3)
        teacher, student = 'itmt' + suffix, 'itms' + suffix
        created = []
        try:
            for name, role in [(teacher, 'teacher'), (student, 'student')]:
                docker('exec', '-i', 'ai-contest-lab-portal-1', 'python', '-m', 'app.cli', 'add-user',
                       '--username', name, '--role', role, '--password-file', '-', input_text=PASSWORD + '\n')
            t, s = Browser(), Browser()
            t.login(teacher); s.login(student)
            status, overview = t.request('/teacher/practice')
            self.assertEqual(status, 200)
            self.assertIn(student.encode(), overview)
            self.assertIn('尚未提交'.encode(), overview)
            # Repeated submissions are two submissions but just one distinct practiced question.
            _, question_page = s.request('/practice/np-01')
            student_csrf = re.search(rb'name="csrf" value="([^"]+)"', question_page).group(1).decode()
            for _ in range(2):
                code, _ = s.request('/practice/np-01', urllib.parse.urlencode(
                    {'csrf': student_csrf, 'answer': '[1, 2, 3]'}).encode())
                self.assertEqual(code, 200)
            status, overview = t.request('/teacher/practice')
            row = re.search(rb'<tr><td>' + student.encode() + rb'</td><td>(\d+)</td><td>(\d+)</td>', overview)
            self.assertIsNotNone(row)
            self.assertEqual((row.group(1), row.group(2)), (b'2', b'1'))
            status, plans = t.request('/teacher/learning')
            self.assertEqual(status, 200)
            csrf_plan = re.search(rb'name="csrf" value="([^"]+)"', plans).group(1).decode()
            selected = re.search(rb'<option value="([0-9]+)">' + student.encode() + rb'</option>', plans)
            self.assertIsNotNone(selected)
            student_id = selected.group(1).decode()
            assignment = urllib.parse.urlencode({'student_id': student_id, 'release_id': RELEASE,
                                                 'csrf': csrf_plan}).encode()
            code, _ = t.request('/teacher/learning', assignment)
            self.assertEqual(code, 200)
            _, homepage = s.request('/student/')
            self.assertIn('待完成'.encode(), homepage)
            self.assertIn(RELEASE.encode(), homepage)
            code, _ = s.request('/teacher/learning/verify', assignment)
            self.assertEqual(code, 403)
            code, _ = t.request('/teacher/learning/verify', assignment)
            self.assertEqual(code, 200)
            _, homepage = s.request('/student/')
            self.assertIn('已由教师确认完成'.encode(), homepage)
            _, page = t.request(f'/courses/{RELEASE}')
            csrf = re.search(rb'name="csrf" value="([^"]+)"', page).group(1).decode()
            for vis in ('teacher', 'student'):
                filename = f'test-{suffix}-{vis}.pdf'
                status, result = t.upload(csrf, vis, filename, b'%PDF-1.4\n%%EOF')
                self.assertEqual(status, 200, result[:300])
                match = re.search(rb'/materials/([0-9a-f]{32})[^>]*>[^<]*</a></li>', result)
                # Locate the specific generated ID from the row carrying this unique filename.
                row = re.search(rb'<li><span>' + filename.encode() + rb'.*?</li>', result, re.S)
                self.assertIsNotNone(row, result[:1000])
                item = re.search(rb'/materials/([0-9a-f]{32})', row.group()).group(1).decode()
                created.append(item)
                code, _ = s.request(f'/courses/{RELEASE}/materials/{item}')
                self.assertEqual(code, 404 if vis == 'teacher' else 200)
            _, student_page = s.request(f'/courses/{RELEASE}')
            self.assertNotIn(f'test-{suffix}-teacher.pdf'.encode(), student_page)
            self.assertIn(f'test-{suffix}-student.pdf'.encode(), student_page)
            # A student is forbidden to upload even if they have a valid CSRF token.
            token = re.search(rb'name="csrf" value="([^"]+)"', student_page).group(1).decode()
            code, _ = s.upload(token, 'student', 'forbidden.pdf', b'%PDF-1.4\n%%EOF')
            self.assertEqual(code, 403)
        finally:
            # Remove only artifacts created by this test; never delete real student materials.
            for item in created:
                docker('exec', 'ai-contest-lab-portal-1', 'python', '-c',
                       "import shutil,sys;shutil.rmtree('/srv/portal/course_materials/' + sys.argv[1] + '/' + sys.argv[2])",
                       RELEASE, item)
            for name in (teacher, student):
                subprocess.run(['docker', 'exec', 'ai-contest-lab-portal-1', 'python', '-m', 'app.cli',
                                'delete-user', '--username', name], capture_output=True, timeout=30)


if __name__ == '__main__':
    unittest.main()
