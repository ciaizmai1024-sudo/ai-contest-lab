"""UI 改版后的登录冒烟检查：逐个页面确认 200、无 Jinja/500 错误，并检查关键文案。"""
import http.cookiejar, os, re, sys, urllib.error, urllib.parse, urllib.request

BASE = "http://127.0.0.1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class S:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def get(self, path):
        try:
            with self.op.open(BASE + path, timeout=30) as r:
                return r.getcode(), r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")

    def post(self, path, data):
        req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(data).encode())
        try:
            with self.op.open(req, timeout=30) as r:
                return r.getcode(), r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")


def csrf_of(page):
    m = re.search(r'name="csrf" value="([^"]+)"', page)
    return m.group(1) if m else ""


def main():
    pw = open(os.path.join(ROOT, "data", "secrets", "initial_admin.txt")).read().strip()
    s = S()
    code, page = s.get("/")
    assert code == 200, code
    code, page = s.post("/login", {"csrf": csrf_of(page), "username": "admin",
                                   "password": pw, "next": "/"})
    if code != 200 or 'action="/login"' in page:
        print("登录失败：code=%s（口令可能已被改，后续检查不可信）" % code)
        return 2
    pages = ["/student/", "/teacher/", "/teacher/learning", "/teacher/practice",
             "/teacher/resources", "/teacher/assignments", "/courses/",
             "/courses/day01-numpy-v1", "/courses/day14-pytorch-tensor",
             "/practice/?page=1", "/practice/mistakes", "/review/", "/assignments/",
             "/student/connect", "/password"]
    bad = 0
    for p in pages:
        code, body = s.get(p)
        flag = ""
        if code in (401, 403, 500, 502, 503):
            flag = " <== 检查"
        if "jinja2" in body.lower() or "Internal Server Error" in body:
            flag += " <== 模板错误"
        if code not in (200, 302, 303, 404) or flag:
            bad += 1
        print(f"{code:>4}  {p}{flag}")
    # 作业/练习详情（若存在任务）
    code, body = s.get("/teacher/assignments")
    for aid in set(re.findall(r"/teacher/assignments/(\d+)", body)):
        code, b2 = s.get("/teacher/assignments/" + aid)
        print(f"{code:>4}  /teacher/assignments/{aid}{' <== 检查' if code != 200 else ''}")
        if code != 200:
            bad += 1
    code, body = s.get("/assignments/")
    for aid in set(re.findall(r"/assignments/(\d+)", body)):
        code, b2 = s.get("/assignments/" + aid)
        print(f"{code:>4}  /assignments/{aid}{' <== 检查' if code != 200 else ''}")
        if code != 200:
            bad += 1
    # 一道题的详情页
    code, body = s.get("/practice/?page=1")
    qids = re.findall(r"/practice/([a-z]+-\d+)", body)
    if qids:
        code, b2 = s.get("/practice/" + qids[0])
        print(f"{code:>4}  /practice/{qids[0]}{' <== 检查' if code != 200 else ''}")
        if code != 200:
            bad += 1
    code, css = s.get("/static/app.css")
    print(f"{code:>4}  /static/app.css  bytes={len(css)}  新版={'是' if ':root' in css else '否'}")
    if ":root" not in css:
        bad += 1
    print("问题数:", bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
