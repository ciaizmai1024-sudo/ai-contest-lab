#!/usr/bin/env python3
"""Authenticated route/asset smoke for the isolated V0.5 Portal only."""
import http.cookiejar,os,re,sys,urllib.error,urllib.parse,urllib.request
from urllib.parse import urlparse
BASE=os.environ.get('PORTAL_URL','');USER=os.environ.get('MATERIAL_TEST_USER','');PWFILE=os.environ.get('MATERIAL_TEST_PASSWORD_FILE','')
u=urlparse(BASE)
if not BASE or not USER or not PWFILE:raise SystemExit('BLOCKED: provide PORTAL_URL, MATERIAL_TEST_USER, MATERIAL_TEST_PASSWORD_FILE')
if u.scheme!='http' or u.hostname not in ('127.0.0.1','localhost') or u.port!=18080:raise SystemExit('REFUSED: test script is restricted to isolated localhost:18080')
class C:
 def __init__(self):self.jar=http.cookiejar.CookieJar();self.op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
 def req(self,path,data=None):
  q=urllib.request.Request(BASE+path,data=urllib.parse.urlencode(data).encode() if data is not None else None)
  try:
   with self.op.open(q,timeout=25) as r:return r.status,r.read()
  except urllib.error.HTTPError as e:return e.code,e.read()
c=C();_,body=c.req('/');csrf=re.search(rb'name="csrf" value="([^"]+)"',body).group(1).decode()
password=open(PWFILE,encoding='utf-8').read().strip();c.req('/login',{'csrf':csrf,'username':USER,'password':password,'next':'/visual-lab/'})
status,home=c.req('/visual-lab/');assert status==200
ids=re.findall(rb'href="/visual-lab/([a-z0-9-]+)"',home)
ids=[x.decode() for x in ids]
assert len(ids)==40,len(ids)
for eid in ids:
 status,page=c.req('/visual-lab/'+eid)
 assert status==200 and eid.encode() in page,(eid,status)
assets=['/static/visual-lab/numpy-core.js','/static/visual-lab/numpy-ui.js','/static/visual-lab/advanced-core.js','/static/visual-lab/advanced-ui.js']
for asset in assets:
 status,body=c.req(asset);assert status==200 and body,(asset,status)
print(f'PASS isolated visual lab HTTP: auth, {len(ids)} experiment pages, {len(assets)} JS assets')
