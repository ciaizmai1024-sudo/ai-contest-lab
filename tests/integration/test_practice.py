"""285 题在线专项练习 (题库加载 + 学生答题 + 错题本 + 教师统计).

真实运行的 compose 栈; 学生账号通过门户 HTTP 界面操作 (不直接写数据库)。
"""
import json
import os
import re
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BANK = os.path.join(ROOT, "curriculum", "question_bank", "bank.json")
BASE = os.environ.get("PORTAL_URL", "http://127.0.0.1")
TEACHER_USER = "admin"


def sh(cmd):
    return subprocess.run(["sg", "docker", "-c", cmd], capture_output=True, text=True, timeout=180)


class Session:
    def __init__(self):
        import http.cookiejar
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def get(self, path):
        try:
            with self.op.open(BASE + path, timeout=25) as r:
                return r.getcode(), r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")

    def post(self, path, data):
        req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(data).encode())
        try:
            with self.op.open(req, timeout=25) as r:
                return r.getcode(), r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")

    def csrf(self, page):
        m = re.search(r'name="csrf" value="([^"]+)"', page)
        return m.group(1) if m else ""

    def login(self, user, password):
        _, page = self.get("/")
        code, page = self.post("/login", {"username": user, "password": password, "csrf": self.csrf(page)})
        return code, page


def new_student(username, password):
    sh(f"docker exec ai-contest-lab-portal-1 python -m app.cli delete-user --username {username}")
    r = sh(f"docker exec ai-contest-lab-portal-1 sh -c "
           f"'echo {password} | python -m app.cli add-user --username {username} "
           f"--role student --password-file -'")
    assert r.returncode == 0, r.stderr
    return username, password


def rm_student(username):
    sh(f"docker exec ai-contest-lab-portal-1 python -m app.cli delete-user --username {username}")


class Test01QuestionBank(unittest.TestCase):
    """题库文件本身: 数量配额与结构 (真正逐题运行由 tools/check_question_bank.py 在镜像内验证)。"""

    def test_01_counts_and_shape(self):
        data = json.load(open(BANK, encoding="utf-8"))
        qs = data["questions"]
        self.assertEqual(len(qs), 285)
        quota = {"NumPy": 25, "Pandas": 80, "Matplotlib": 20, "Seaborn": 20, "sklearn": 20, "OpenCV": 50, "PyTorch": 70}
        got = {}
        for q in qs:
            got[q["topic"].split("/")[0]] = got.get(q["topic"].split("/")[0], 0) + 1
        self.assertEqual(got, quota)
        for q in qs:
            self.assertIn(q["kind"], ("output", "blank"))
            self.assertTrue(q["code"].strip())
            self.assertIn(q["answer"], q["accepted"])
            if q["kind"] == "blank":
                self.assertEqual(q["code"].count("____"), 1, q["id"])
            else:
                self.assertNotIn("____", q["code"], q["id"])

    def test_03_validator_actually_catches_a_wrong_answer(self):
        """反向验证: 故意改错一题, 校验器必须报错 (否则上面的 PASS 没有意义)。"""
        import shutil
        bad_dir = os.path.join(ROOT, "reports", "question_bank")
        os.makedirs(bad_dir, exist_ok=True)
        bad = os.path.join(bad_dir, "bad_bank_for_selftest.json")
        shutil.copyfile(BANK, bad)
        data = json.load(open(bad, encoding="utf-8"))
        for q in data["questions"]:
            if q["id"] == "pd-34":
                q["answer"] = "[99.9, 81.5]"
                q["accepted"] = ["[99.9, 81.5]"]
        json.dump(data, open(bad, "w", encoding="utf-8"), ensure_ascii=False)
        try:
            r = sh(f'docker run --rm -v $PWD:/work -w /work -u 1000 -e HOME=/tmp '
                   f'ai-contest-notebook:stable python tools/check_question_bank.py '
                   f'/work/reports/question_bank/bad_bank_for_selftest.json')
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("FAIL question bank", r.stdout)
            self.assertIn("pd-34", r.stdout)
        finally:
            os.remove(bad)

    def test_02_bank_validator_passes_in_image(self):
        """在 notebook 镜像里逐题运行题库 (答案错了必须失败)。"""
        r = sh(f'docker run --rm -v $PWD:/work -w /work -u 1000 -e HOME=/tmp '
               f'ai-contest-notebook:stable python tools/check_question_bank.py')
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-800:])
        self.assertIn("PASS question bank", r.stdout)


class Test02StudentPractice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = "Practice123!"
        cls.user, _ = new_student("itest_pra", cls.pw)
        cls.s = Session()
        code, page = cls.s.login(cls.user, cls.pw)
        assert code == 200, page[:300]

    @classmethod
    def tearDownClass(cls):
        rm_student(cls.user)

    def test_01_home_shows_bank_size(self):
        _, page = self.s.get("/student/")
        m = re.search(r"在线专项练习（(\d+) 题）", page)
        self.assertIsNotNone(m, page[:300])
        self.assertEqual(int(m.group(1)), 285)
        self.assertIn("Tensor创建、维度、索引与设备迁移", page)
        self.assertIn("OpenCV图像基础：NumPy数组、颜色空间、ROI与缩放", page)
        self.assertIn("模块二 PyTorch专项训练", page)
        self.assertIn("模块三 OpenCV专项训练", page)
        code, page = self.s.get("/courses/day01-numpy-v1")
        self.assertEqual(code, 200)
        self.assertIn("课程材料", page)
        self.assertIn("01_知识点讲解.ipynb", page)
        code, _ = self.s.get("/courses/does-not-exist")
        self.assertEqual(code, 404)

    def test_02_list_and_question_pages(self):
        code, page = self.s.get("/practice/")
        self.assertEqual(code, 200)
        first_rows=page.count("<tr>") - 1
        self.assertEqual(first_rows,min(25,int(re.search(r'当前筛选 <b>(\d+)</b> 题',page).group(1))))
        filtered=int(re.search(r'当前筛选 <b>(\d+)</b> 题',page).group(1))
        self.assertIn('下一页', page)
        code, second = self.s.get('/practice/?page=2')
        self.assertEqual(code, 200)
        self.assertEqual(second.count('<tr>') - 1, max(0, min(25,filtered-25)))
        self.assertNotEqual(re.search(r'href="/practice/([a-z]+-\d+)"', page).group(1),
                            re.search(r'href="/practice/([a-z]+-\d+)"', second).group(1))
        qid = re.search(r'href="/practice/([a-z]+-\d+)"', page).group(1)
        code, page = self.s.get(f"/practice/{qid}")
        self.assertEqual(code, 200)
        self.assertIn('pre class="code"', page)

    def test_03_wrong_then_right_and_mistake_book(self):
        _, page = self.s.get("/practice/")
        qid = re.search(r'href="/practice/([a-z]+-\d+)"', page).group(1)
        code, page = self.s.get(f"/practice/{qid}")
        code, page = self.s.post(f"/practice/{qid}", {"answer": "完全不相干的回答", "csrf": self.s.csrf(page)})
        self.assertEqual(code, 200)
        self.assertIn("不对", page)
        # 错过之后进入错题本
        code, page = self.s.get("/practice/mistakes")
        self.assertEqual(code, 200)
        self.assertIn(qid, page)
        # 错误后不可自动泄露答案，也不能通过伪造查询参数伪造正确反馈。
        code, page = self.s.get(f"/practice/{qid}?feedback=FAKE&correct=1")
        self.assertNotIn("参考答案：</b>", page)
        self.assertIn("不对", page)
        code, page = self.s.post(f"/practice/{qid}/answer", {"csrf": self.s.csrf(page)})
        m = re.search(r"参考答案：</b><code>(.*?)</code>", page)
        self.assertIsNotNone(m)
        code, page = self.s.post(f"/practice/{qid}", {"answer": m.group(1), "csrf": self.s.csrf(page)})
        self.assertIn("正确", page)
        code, page = self.s.get("/practice/mistakes")
        self.assertNotIn(qid, page)

    def test_04_requires_login(self):
        anon = Session()
        code, page = anon.get("/practice/")     # 重定向到登录页 (urllib 会自动跟随)
        self.assertNotIn("模块一专项练习", page)

    def test_07_hint_is_recorded_and_review_queue_is_separate(self):
        code, page = self.s.get('/practice/np-02')
        self.assertEqual(code, 200)
        csrf = self.s.csrf(page)
        code, _ = self.s.post('/practice/np-02/hint', {'level': '3', 'csrf': csrf})
        self.assertEqual(code, 400)
        code, page = self.s.post('/practice/np-02/hint', {'level': '1', 'csrf': csrf})
        self.assertEqual(code, 200)
        self.assertIn('先复习知识点', page)
        code, page = self.s.post('/practice/np-02', {'answer': 'arange', 'csrf': self.s.csrf(page)})
        self.assertEqual(code, 200)
        self.assertIn('正确', page)
        code, page = self.s.get('/review/')
        self.assertEqual(code, 200)
        self.assertIn('np-02', page)
        self.assertIn('待复习', page)
        # Assisted correction needs same-topic independent variants, not repeated original answers.
        bank = {q['id']: q for q in json.load(open(BANK, encoding='utf-8'))['questions']}
        for _ in range(2):
            _, review = self.s.get('/review/')
            code, page = self.s.post('/review/np-02/start', {'csrf': self.s.csrf(review)})
            self.assertEqual(code, 200)
            variant = re.search(r'<h2>([a-z]+-\d+) ·', page).group(1)
            self.assertNotEqual(variant, 'np-02')
            self.assertEqual(bank[variant]['topic'], bank['np-02']['topic'])
            _, page = self.s.post(f'/practice/{variant}', {'answer': bank[variant]['answer'],
                                                            'csrf': self.s.csrf(page)})
            self.assertIn('正确', page)
        _, review = self.s.get('/review/')
        code, _ = self.s.post('/review/np-02/start', {'csrf': self.s.csrf(review)})
        self.assertEqual(code, 409)  # 1-day interval has not elapsed
        _, page = self.s.get('/practice/np-02')
        _, page = self.s.post('/practice/np-02', {'answer': 'arange', 'csrf': self.s.csrf(page)})
        self.assertIn('正确', page)
        check = sh("docker exec ai-contest-lab-portal-1 python -c "
                   "\"from app.db import SessionLocal; from app.models import User,ReviewState; "
                   "from sqlalchemy import select; d=SessionLocal(); u=d.scalar(select(User).where(User.username=='itest_pra')); "
                   "r=d.get(ReviewState,(u.id,'np-02')); print(r.streak,r.state)\"")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertEqual(check.stdout.strip(), '2 review_passed')

    def test_06_output_whitespace_is_not_collapsed(self):
        code, page = self.s.get("/practice/np-01")
        self.assertEqual(code, 200)
        code, page = self.s.post("/practice/np-01", {"answer": "[1,  2, 3]", "csrf": self.s.csrf(page)})
        self.assertIn("不对", page)
        code, page = self.s.post("/practice/np-01", {"answer": "[1, 2, 3]", "csrf": self.s.csrf(page)})
        self.assertIn("正确", page)

    def test_05_answer_is_not_in_code_before_submit(self):
        _, page = self.s.get("/practice/np-15")
        self.assertIn("a[a &gt; 10].tolist()", page)   # output 题型: 代码里本来就有完整表达式
        _, page = self.s.get("/practice/mp-01")
        self.assertNotIn("plt.bar(df['city']", page)   # blank 题型在提交前不应把答案印在页面上


class Test03TeacherView(unittest.TestCase):
    def test_01_teacher_sees_stats_and_student_cannot(self):
        t = Session()
        admin_pw = open(os.path.join(ROOT, "data", "secrets", "initial_admin.txt"),
                        encoding="utf-8").read().strip()
        code, page = t.login(TEACHER_USER, admin_pw)
        if code != 200:
            self.skipTest("admin 口令已被改, 无法登录教师端 (运维待办: 凭证轮换)")
        code, page = t.get("/teacher/practice")
        self.assertEqual(code, 200)
        self.assertIn("专项练习进度", page)
        code, page = t.get("/teacher/resources")
        self.assertEqual(code, 200)
        self.assertIn("宿主机与Notebook资源状态", page)
        self.assertIn("数据目录磁盘使用率", page)
        s = Session()
        code, page = s.get("/teacher/practice")   # 匿名访问会被重定向到登录页
        self.assertNotIn("专项练习进度", page)
        self.assertNotIn("宿主机与Notebook资源状态", page)
        self.assertEqual(code, 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
