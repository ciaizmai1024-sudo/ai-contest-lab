#!/usr/bin/env python3
"""HTTP smoke for isolated notebook grader dev only. Never defaults to production."""
import http.cookiejar,os,re,sys,urllib.error,urllib.parse,urllib.request
from urllib.parse import urlparse
BASE=os.environ.get('PORTAL_URL','');STUDENT=os.environ.get('TEST_STUDENT','');TEACHER=os.environ.get('TEST_TEACHER','')
SP=os.environ.get('TEST_STUDENT_PASSWORD_FILE','');TP=os.environ.get('TEST_TEACHER_PASSWORD_FILE','')
u=urlparse(BASE)
if u.scheme!='http' or u.hostname not in ('127.0.0.1','localhost') or u.port!=18085:
 raise SystemExit('REFUSED: restricted to isolated grader dev Portal localhost:18085')
class C:
 def __init__(self):self.jar=http.cookiejar.CookieJar();self.op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
 def req(self,p,data=None):
  q=urllib.request.Request(BASE+p,data=urllib.parse.urlencode(data).encode() if data is not None else None)
  try:
   with self.op.open(q,timeout=30) as r:return r.status,r.headers,r.read()
  except urllib.error.HTTPError as e:return e.code,e.headers,e.read()
def login(user,pfile):
 c=C();_,_,p=c.req('/');csrf=re.search(rb'name="csrf" value="([^"]+)"',p).group(1).decode()
 code,_,_=c.req('/login',{'csrf':csrf,'username':user,'password':open(pfile).read().strip(),'next':'/'})
 assert code==200,(user,code)
 return c
s=login(STUDENT,SP)
code,_,listing=s.req('/student/notebooks/')
count_unsupported=listing.count('暂未接入自动评分'.encode());assert code==200 and count_unsupported==129,(code,count_unsupported)
assert listing.count(b'<section class="card">')==133 # one summary card + 132 manifest Notebook rows
code,_,detail=s.req('/student/notebooks/day01-fill-code')
assert code==200 and b'9.0 / 9.0' in detail and b'AST' in detail
assert b'np.zeros((3, 4))' not in detail # expected answer remains hidden
code,_,_=s.req('/teacher/daily-progress/');assert code==403
teacher=login(TEACHER,TP)
code,_,daily=teacher.req('/teacher/daily-progress/')
assert code==200 and 'Day01临时验收'.encode() in daily and b'9.0' in daily
m=re.search(rb'href="/teacher/daily-progress/(\d+)\?day=',daily);assert m
code,_,row=teacher.req('/teacher/daily-progress/'+m.group(1).decode())
link=re.search(rb'href="(/teacher/daily-progress/\d+/notebooks/day01-fill-code)"',row);assert link
code,_,nb=teacher.req(link.group(1).decode());assert code==200 and 'AST结构评卷'.encode() in nb
print('PASS: 132 Notebook catalog rows (4 graded/128 explicit unsupported), student 9/9 + hidden answer absent, teacher Beijing-day/detail view')
