"""Portal material permissions end-to-end, using throwaway course attachments and test users."""
import base64
import http.cookiejar
import re
import secrets
import subprocess
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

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
            raise AssertionError(f'login failed for {name}: {code} body={body[-500:]!r}')
        return token

    def multipart(self, path, fields, files):
        boundary = '----aclab' + secrets.token_hex(12)
        chunks=[]
        for key,value in fields.items():
            chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
        for field,filename,mimetype,payload in files:
            chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; filename="{filename}"\r\nContent-Type: {mimetype}\r\n\r\n'.encode()+payload+b'\r\n')
        chunks.append(f'--{boundary}--\r\n'.encode())
        return self.request(path,b''.join(chunks),{'Content-Type':f'multipart/form-data; boundary={boundary}'})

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
    def test_batch_homework_and_server_checked_due_time(self):
        suffix=secrets.token_hex(3); teacher='hbtt'+suffix; first='hbt1'+suffix; second='hbt2'+suffix
        names=(teacher,first,second); assignment_ids=[]; student_ids=[]; own={}
        notebook=b'{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":5}'
        try:
            for name,role in ((teacher,'teacher'),(first,'student'),(second,'student')):
                docker('exec','-i','ai-contest-lab-portal-1','python','-m','app.cli','add-user',
                       '--username',name,'--role',role,'--password-file','-',input_text=PASSWORD+'\n')
                docker('exec','-i','ai-contest-lab-portal-1','python','-m','app.cli','set-password',
                       '--username',name,'--password-file','-',input_text=PASSWORD+'\n')
            t,s1,s2=Browser(),Browser(),Browser()
            t.login(teacher);s1.login(first);s2.login(second)
            _,page=t.request('/teacher/assignments')
            token=re.search(rb'name="csrf" value="([^"]+)"',page).group(1).decode()
            picked={}
            for name in (first,second):
                m=re.search(rb'<option value="([0-9]+)">' + name.encode() + '（'.encode(),page)
                self.assertIsNotNone(m,page[:400]); picked[name]=m.group(1).decode()
            student_ids=[picked[first],picked[second]]
            due=(datetime.now(ZoneInfo('Asia/Shanghai'))+timedelta(days=2)).strftime('%Y-%m-%dT%H:%M')
            code,body=t.request('/teacher/assignments',urllib.parse.urlencode({
                'csrf':token,'student_ids':f"{picked[first]},{picked[second]}",'title':'V04 batch homework '+suffix,
                'description':'提交最终Notebook。','release_ids':'day09-module1-mock','mode':'homework',
                'due_local':due}).encode())
            self.assertEqual(code,200,body[:400]); self.assertIn('已布置 2 个任务'.encode(),body)
            assignment_ids=sorted(set(re.findall(rb'/teacher/assignments/([0-9a-f]{32})',body)))
            assignment_ids=[x.decode() for x in assignment_ids]
            self.assertEqual(len(assignment_ids),2,assignment_ids)
            self.assertEqual(sorted(re.findall(rb'<input type="hidden" name="submission_id"',b'')),[])
            # the teacher sees the Beijing-time rendering of the UTC instant, not the raw container clock
            expected=(datetime.now(ZoneInfo('Asia/Shanghai'))+timedelta(days=2)).strftime('%Y-%m-%d %H:')
            self.assertIn(expected.encode(),body)
            for name,student in ((first,s1),(second,s2)):
                _,listing=student.request('/assignments/')
                mine=re.findall(rb'href="/assignments/([0-9a-f]{32})"',listing)
                self.assertEqual(len(mine),1,listing[:400])
                self.assertIn(mine[0].decode(),assignment_ids)
                self.assertIn('未开始'.encode(),listing)
                self.assertIn('截止（北京时间）'.encode(),listing)
                own[name]=mine[0].decode()
            self.assertNotEqual(own[first],own[second])
            # a due time in the past is refused instead of silently creating an impossible task
            code,body=t.request('/teacher/assignments',urllib.parse.urlencode({
                'csrf':token,'student_ids':picked[first],'title':'past due','release_ids':'day09-module1-mock',
                'mode':'homework','due_local':(datetime.now(ZoneInfo('Asia/Shanghai'))-timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')}).encode())
            self.assertEqual(code,400,body[:300])
            # and the timed simulation rejects a fixed due date instead of mixing two timing models
            code,body=t.request('/teacher/assignments',urllib.parse.urlencode({
                'csrf':token,'student_ids':picked[first],'title':'wrong timing','mode':'practice_exam',
                'release_ids':'day09-module1-mock,sample-student-m2-v1,sample-student-m3-v1',
                'due_local':due}).encode())
            self.assertEqual(code,400,body[:300])
            # enforce expiry server-side: the student's submission is rejected after the stored instant
            expire=("from datetime import datetime,timedelta,timezone;from app.db import SessionLocal;"
                    "from app.models import HomeworkAssignment as H;"
                    f"d=SessionLocal();r=d.get(H,'{own[first]}');"
                    "r.due_at=datetime.now(timezone.utc)-timedelta(minutes=1);d.commit();d.close()")
            docker('exec','ai-contest-lab-portal-1','python','-c',expire)
            _,page=s1.request('/assignments/'+own[first])
            self.assertIn('已到截止时间'.encode(),page)
            self.assertNotIn('/submit',page.decode('utf-8','ignore').split('我的提交版本')[0])
            token2=re.search(rb'name="csrf" value="([^"]+)"',page).group(1).decode()
            code,_=s1.multipart('/assignments/'+own[first]+'/submit',{'csrf':token2},
                               [('files','answer.ipynb','application/json',notebook)])
            self.assertEqual(code,409)
            # the other student's task is unaffected
            code,_=s2.multipart('/assignments/'+own[second]+'/submit',{'csrf':re.search(
                rb'name="csrf" value="([^"]+)"',s2.request('/assignments/'+own[second])[1]).group(1).decode()},
                [('files','answer.ipynb','application/json',notebook)])
            self.assertEqual(code,200)
        finally:
            if assignment_ids:
                cleanup=("from app.db import SessionLocal;"
                         "from app.models import AssignmentGrade,AssignmentSubmission,ExamSession,HomeworkAssignment;"
                         f"ids={assignment_ids!r};d=SessionLocal();"
                         "subs=d.query(AssignmentSubmission).filter(AssignmentSubmission.assignment_id.in_(ids)).all();"
                         "subids=[x.id for x in subs];"
                         "d.query(AssignmentGrade).filter(AssignmentGrade.submission_id.in_(subids)).delete(synchronize_session=False);"
                         "d.query(AssignmentSubmission).filter(AssignmentSubmission.assignment_id.in_(ids)).delete(synchronize_session=False);"
                         "d.query(ExamSession).filter(ExamSession.assignment_id.in_(ids)).delete(synchronize_session=False);"
                         "d.query(HomeworkAssignment).filter(HomeworkAssignment.id.in_(ids)).delete(synchronize_session=False);d.commit();d.close()")
                subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-c',cleanup],capture_output=True,timeout=30)
            for uid in student_ids:
                subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-c',
                    f"import os,shutil;root='/srv/portal/assignment_files/{uid}';"
                    "[os.chmod(os.path.join(dp,d),0o700) for dp,dns,fn in os.walk(root) for d in dns];"
                    "(os.chmod(root,0o700) if os.path.isdir(root) else None);shutil.rmtree(root,ignore_errors=True)"],
                    capture_output=True,timeout=30)
            for name in names:
                subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-m','app.cli','delete-user','--username',name],capture_output=True,timeout=30)

    def test_homework_snapshot_grade_csv_and_server_timed_practice_exam(self):
        suffix=secrets.token_hex(3); teacher='itmt'+suffix; student='itms'+suffix
        other='itmo'+suffix
        assignment_ids=[]; student_id=None; other_created=False
        notebook=b'{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":5}'
        png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/p7sAAAAASUVORK5CYII=')
        try:
            for name,role in ((teacher,'teacher'),(student,'student')):
                docker('exec','-i','ai-contest-lab-portal-1','python','-m','app.cli','add-user',
                       '--username',name,'--role',role,'--password-file','-',input_text=PASSWORD+'\n')
                docker('exec','-i','ai-contest-lab-portal-1','python','-m','app.cli','set-password',
                       '--username',name,'--password-file','-',input_text=PASSWORD+'\n')
            t,s=Browser(),Browser();t.login(teacher);s.login(student)
            def create(title, releases, mode):
                _,page=t.request('/teacher/assignments')
                token=re.search(rb'name="csrf" value="([^"]+)"',page).group(1).decode()
                nonlocal student_id
                if student_id is None:
                    student_id=re.search(rb'<option value="([0-9]+)">' + student.encode() + '（'.encode(),page).group(1).decode()
                fields={'student_ids':student_id,'title':title,'description':'课程Notebook文件提交。',
                        'release_ids':','.join(releases),'mode':mode,'csrf':token}
                code,listing=t.request('/teacher/assignments',urllib.parse.urlencode(fields).encode())
                self.assertEqual(code,200)
                match=re.search(rb'href="/teacher/assignments/([0-9a-f]{32})"',listing)
                self.assertIsNotNone(match,listing[:500])
                aid=match.group(1).decode();assignment_ids.append(aid);return aid

            hw=create('V04 homework '+suffix,['day09-module1-mock'],'homework')
            _,page=s.request('/assignments/'+hw)
            self.assertIn(b'work/',page) if b'work/' in page else self.assertIn(b'.ipynb',page)
            token=re.search(rb'name="csrf" value="([^"]+)"',page).group(1).decode()
            code,page=s.multipart('/assignments/'+hw+'/submit',{'csrf':token},[
                ('files','answer.ipynb','application/json',notebook),('files','screen.png','image/png',png)])
            self.assertEqual(code,200,page[:300]);self.assertIn(b'v1',page)
            link=re.search(rb'href="(/assignments/[^\"]+/files/[^\"]+)"',page)
            self.assertIsNotNone(link,page[:800])
            file_url=link.group(1).decode()
            code,download=s.request(file_url)
            self.assertEqual(code,200);self.assertIn(b'nbformat',download)
            # A second submission creates v2 without overwriting the immutable v1 snapshot.
            token=re.search(rb'name="csrf" value="([^"]+)"',page).group(1).decode()
            newer=b'{"cells":[],"metadata":{"revision":2},"nbformat":4,"nbformat_minor":5}'
            code,page=s.multipart('/assignments/'+hw+'/submit',{'csrf':token},[
                ('files','answer.ipynb','application/json',newer)])
            self.assertEqual(code,200);self.assertIn(b'v2',page)
            old_code,old_download=s.request(file_url)
            self.assertEqual(old_code,200);self.assertNotIn(b'revision',old_download)
            # a second student must not see this assignment, its files, or appear in the owner's listing
            docker('exec','-i','ai-contest-lab-portal-1','python','-m','app.cli','add-user',
                   '--username',other,'--role','student','--password-file','-',input_text=PASSWORD+'\n')
            docker('exec','-i','ai-contest-lab-portal-1','python','-m','app.cli','set-password',
                   '--username',other,'--password-file','-',input_text=PASSWORD+'\n')
            other_created=True; o=Browser(); o.login(other)
            self.assertEqual(o.request('/assignments/'+hw)[0],404)
            self.assertEqual(o.request(file_url)[0],404)
            _,own_list=s.request('/assignments/')
            self.assertIn(hw.encode(),own_list)
            _,review=t.request('/teacher/assignments/'+hw)
            subid=re.search(rb'grade.*?name="submission_id" value="([0-9a-f]{32})"',review,re.S).group(1).decode()
            token=re.search(rb'name="csrf" value="([^"]+)"',review).group(1).decode()
            code,_=t.request(f'/teacher/assignments/{hw}/grade',urllib.parse.urlencode({
                'csrf':token,'submission_id':subid,'score':'87.5','comments':'teacher-reviewed'}).encode())
            self.assertEqual(code,200)
            code,csvdata=t.request('/teacher/assignment-grades.csv')
            self.assertEqual(code,200);self.assertIn(b'87.5',csvdata)
            # snapshot integrity CLI: clean store passes, a tampered byte is reported
            verify=subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-m','app.cli','verify-assignments'],capture_output=True,text=True,timeout=60)
            self.assertEqual(verify.returncode,0,verify.stdout+verify.stderr)
            self.assertIn('PASS', verify.stdout)
            tamper=("import json,os;from app.db import SessionLocal;from app.models import AssignmentSubmission as S;"
                    "d=SessionLocal();r=d.query(S).order_by(S.submitted_at).first();"
                    "p=os.path.join(os.environ['ASSIGNMENT_FILES_DIR'],r.snapshot_path);"
                    "m=json.loads(r.metadata_json)[0];f=os.path.join(p,m['stored_name']);"
                    "os.chmod(p,0o770);os.chmod(f,0o660);open(f,'ab').write(b' ');print(f)")
            path=docker('exec','ai-contest-lab-portal-1','python','-c',tamper).stdout.strip()
            self.assertTrue(path)
            verify=subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-m','app.cli','verify-assignments'],capture_output=True,text=True,timeout=60)
            self.assertEqual(verify.returncode,1,verify.stdout+verify.stderr)
            self.assertIn('MISMATCH', verify.stdout)

            exam=create('Practice EXAM-STUDENT-A-V1 '+suffix,
                ['day09-module1-mock','sample-student-m2-v1','sample-student-m3-v1'],'practice_exam')
            _,page=s.request('/assignments/'+exam)
            self.assertIn('练习模拟模式'.encode(),page)
            token=re.search(rb'name="csrf" value="([^"]+)"',page).group(1).decode()
            code,page=s.request(f'/assignments/{exam}/start',urllib.parse.urlencode({'csrf':token}).encode())
            self.assertEqual(code,200);self.assertIn(b'180',page)
            q=("from app.db import SessionLocal; from app.models import ExamSession; from sqlalchemy import select; "
               f"d=SessionLocal(); s=d.get(ExamSession,('{exam}',{student_id})); "
               "print((s.deadline_at-s.started_at).total_seconds()); d.close()")
            actual=docker('exec','ai-contest-lab-portal-1','python','-c',q).stdout.strip()
            self.assertAlmostEqual(float(actual),10800,delta=2)
            # The timer is server-side: a Portal restart must not reset or extend the deadline.
            before=docker('exec','ai-contest-lab-portal-1','python','-c',
                f"from app.db import SessionLocal;from app.models import ExamSession;d=SessionLocal();print(d.get(ExamSession,('{exam}',{student_id})).deadline_at);d.close()").stdout.strip()
            subprocess.run(['docker','restart','ai-contest-lab-portal-1'],capture_output=True,timeout=90)
            for _ in range(40):
                health=subprocess.run(['docker','inspect','--format','{{.State.Health.Status}}','ai-contest-lab-portal-1'],capture_output=True,text=True,timeout=30).stdout.strip()
                if health=='healthy': break
                time.sleep(2)
            else:
                self.fail(f'portal did not become healthy after restart: {health}')
            after=docker('exec','ai-contest-lab-portal-1','python','-c',
                f"from app.db import SessionLocal;from app.models import ExamSession;d=SessionLocal();print(d.get(ExamSession,('{exam}',{student_id})).deadline_at);d.close()").stdout.strip()
            self.assertEqual(before,after)
            code,page=s.request('/assignments/'+exam)
            self.assertEqual(code,200,'session must survive the portal restart')
            # Simulate the server clock reaching deadline: a final upload must be rejected by backend.
            expire=("from datetime import datetime,timedelta,timezone; from app.db import SessionLocal; "
                    "from app.models import ExamSession; "
                    f"d=SessionLocal(); s=d.get(ExamSession,('{exam}',{student_id})); "
                    "s.deadline_at=datetime.now(timezone.utc)-timedelta(seconds=1); d.commit(); d.close()")
            docker('exec','ai-contest-lab-portal-1','python','-c',expire)
            code,page=s.request('/assignments/'+exam)
            self.assertEqual(code,200,'expired exam detail must still render for the owner')
            self.assertIn('已到截止时间'.encode(),page)
            token=re.search(rb'name="csrf" value="([^"]+)"',page).group(1).decode()
            code,_=s.multipart('/assignments/'+exam+'/submit',{'csrf':token},[
                ('files','answer.ipynb','application/json',notebook)])
            self.assertEqual(code,409)
        finally:
            if student_id:
                cleanup=("from app.db import SessionLocal; from app.models import AssignmentGrade,AssignmentSubmission,ExamSession,HomeworkAssignment; "
                         f"ids={assignment_ids!r}; d=SessionLocal(); "
                         "subs=d.query(AssignmentSubmission).filter(AssignmentSubmission.assignment_id.in_(ids)).all(); "
                         "subids=[x.id for x in subs]; d.query(AssignmentGrade).filter(AssignmentGrade.submission_id.in_(subids)).delete(synchronize_session=False); "
                         "d.query(AssignmentSubmission).filter(AssignmentSubmission.assignment_id.in_(ids)).delete(synchronize_session=False); "
                         "d.query(ExamSession).filter(ExamSession.assignment_id.in_(ids)).delete(synchronize_session=False); "
                         "d.query(HomeworkAssignment).filter(HomeworkAssignment.id.in_(ids)).delete(synchronize_session=False); d.commit(); d.close()")
                subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-c',cleanup],capture_output=True,timeout=30)
                subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-c',
                    f"import os,shutil;root='/srv/portal/assignment_files/{student_id}';"
                    "[os.chmod(os.path.join(dp,d),0o700) for dp,dns,fn in os.walk(root) for d in dns];"
                    "(os.chmod(root,0o700) if os.path.isdir(root) else None);"
                    f"shutil.rmtree('/srv/portal/assignment_files/{student_id}',ignore_errors=True)"],capture_output=True,timeout=30)
            for name in (teacher,student):
                subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-m','app.cli','delete-user','--username',name],capture_output=True,timeout=30)
            if other_created:
                subprocess.run(['docker','exec','ai-contest-lab-portal-1','python','-m','app.cli','delete-user','--username',other],capture_output=True,timeout=30)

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
            # The row is located by column order, not by exact tag layout: the UI pass put the
            # counts in class="num" cells across lines, and the point of the check is the numbers.
            row = re.search(rb'<td>' + student.encode() + rb'</td>\s*<td[^>]*>(\d+)</td>\s*<td[^>]*>(\d+)</td>', overview)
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
