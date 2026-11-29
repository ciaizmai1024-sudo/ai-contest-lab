#!/usr/bin/env python3
"""Read-only mastery dashboard HTTP smoke for localhost:18080 isolated dev only."""
import http.cookiejar,os,re,sys,urllib.error,urllib.parse,urllib.request
from urllib.parse import urlparse
BASE=os.environ.get('PORTAL_URL','')
if urlparse(BASE).scheme!='http' or urlparse(BASE).hostname not in ('127.0.0.1','localhost') or urlparse(BASE).port!=18080:
 raise SystemExit('REFUSED: restricted to isolated localhost:18080')
def login(username,pwfile):
 jar=http.cookiejar.CookieJar();op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
 def req(path,data=None):
  q=urllib.request.Request(BASE+path,data=urllib.parse.urlencode(data).encode() if data else None)
  try:
   with op.open(q,timeout=20) as r:return r.status,r.read()
  except urllib.error.HTTPError as e:return e.code,e.read()
 _,p=req('/');csrf=re.search(rb'name="csrf" value="([^"]+)"',p).group(1).decode()
 code,b=req('/login',{'csrf':csrf,'username':username,'password':open(pwfile).read().strip(),'next':'/'})
 assert code==200,(username,code)
 return req
student=login(os.environ['STUDENT_USER'],os.environ['STUDENT_PASSWORD_FILE'])
code,body=student('/student/mastery/')
assert code==200 and '我的知识点进度'.encode() in body,(code,body[:500])
assert '有到期复习待验证'.encode() in body and '创建数组'.encode() in body
code,_=student('/teacher/mastery/');assert code==403
teacher=login(os.environ['TEACHER_USER'],os.environ['TEACHER_PASSWORD_FILE'])
code,body=teacher('/teacher/mastery/')
assert code==200 and '知识点掌握度看板'.encode() in body and 'v05prodcheck'.encode() in body
m=re.search(rb'href="/teacher/mastery/(\d+)"',body);assert m
code,detail=teacher('/teacher/mastery/'+m.group(1).decode())
assert code==200 and '独立正确率 30%'.encode() in detail,(code,detail[:500])
print('PASS isolated mastery HTTP: student own view, teacher matrix/detail, evidence/role gates')
