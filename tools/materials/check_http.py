#!/usr/bin/env python3
"""HTTP smoke check for the isolated V0.5 dev portal only (never defaults to production).

Example: PORTAL_URL=http://127.0.0.1:18080 MATERIAL_TEST_USER=v05mat1 \
         MATERIAL_TEST_PASSWORD_FILE=/tmp/v05-student-password python3 tools/materials/check_http.py
"""
import http.cookiejar
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import urlparse

BASE = os.environ.get("PORTAL_URL", "")
USER = os.environ.get("MATERIAL_TEST_USER", "")
PASSWORD_FILE = os.environ.get("MATERIAL_TEST_PASSWORD_FILE", "")

if not BASE or not USER or not PASSWORD_FILE:
    raise SystemExit("BLOCKED: set PORTAL_URL, MATERIAL_TEST_USER, and MATERIAL_TEST_PASSWORD_FILE")
parsed = urlparse(BASE)
if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost") or parsed.port != 18080:
    raise SystemExit("REFUSED: this smoke script is restricted to isolated localhost:18080 dev stack")


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def request(self, path, data=None):
        req = urllib.request.Request(BASE + path,
            data=urllib.parse.urlencode(data).encode() if data is not None else None)
        try:
            with self.opener.open(req, timeout=25) as response:
                return response.status, response.headers, response.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.headers, exc.read()


def check():
    c = Client()
    code, _, body = c.request("/materials/")
    assert code == 200 and "用户登录".encode() in body and "零基础图解速训手册".encode() not in body
    _, _, login = c.request("/")
    csrf = re.search(rb'name="csrf" value="([^"]+)"', login).group(1).decode()
    password = open(PASSWORD_FILE, encoding="utf-8").read().strip()
    code, _, _ = c.request("/login", {"csrf": csrf, "username": USER,
                                       "password": password, "next": "/materials/"})
    assert code == 200
    code, _, body = c.request("/materials/")
    assert code == 200 and all(x.encode() in body for x in
        ("电子教材中心", "实战教程", "配套Notebook", "60页", "120页正文"))
    assert "教师参考答案".encode() not in body and "教师答案".encode() not in body
    for mid, page in (("quickstart-60", 50), ("practice-tutorial-120", 114)):
        code, _, reader = c.request(f"/materials/reader/{mid}?page={page}")
        assert code == 200 and f"#page={page}".encode() in reader
        code, headers, pdf = c.request(f"/materials/file/{mid}")
        assert code == 200 and headers.get_content_type() == "application/pdf" and pdf.startswith(b"%PDF-")
        code, headers, _ = c.request(f"/materials/file/{mid}?download=1")
        assert code == 200 and "attachment" in headers.get("Content-Disposition", "")
    for nb in ("nb-python", "nb-cnn", "nb-nltk"):
        code, headers, data = c.request(f"/materials/notebook/{nb}")
        assert code == 200 and b'"nbformat": 4' in data
        assert "attachment" in headers.get("Content-Disposition", "")
    code, _, _ = c.request("/materials/file/not-a-material-id")
    assert code == 404
    print("PASS: isolated material HTTP auth, library, reader page jumps, PDF inline/download,")
    print("      notebook downloads, unknown-ID 404, teacher-answer absence")


if __name__ == "__main__":
    try:
        check()
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
