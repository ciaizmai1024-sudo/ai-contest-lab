"""HTTP integration smoke for a disposable v0.7.1 Portal + temporary Postgres only."""
import http.cookiejar,os,re,urllib.parse,urllib.request
BASE=os.environ.get('PORTAL_URL','http://127.0.0.1:18889')
USER=os.environ.get('PORTAL_TEST_USER','v071student')
PASSWORD=os.environ.get('PORTAL_TEST_PASSWORD','')
if not PASSWORD:raise SystemExit('set PORTAL_TEST_PASSWORD for disposable test account')

class BrowserSession:
    def __init__(self):
        self.cookies=http.cookiejar.CookieJar()
        self.opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies))
    def get(self,path):
        with self.opener.open(BASE+path,timeout=20) as r:return r.status,r.read().decode('utf-8','replace')
    def post(self,path,data):
        req=urllib.request.Request(BASE+path,data=urllib.parse.urlencode(data).encode())
        with self.opener.open(req,timeout=20) as r:return r.status,r.read().decode('utf-8','replace')
    def login(self):
        _,page=self.get('/')
        assert 'AI Contest Lab v0.7.8' in page
        token=re.search(r'name="csrf" value="([^"]+)"',page).group(1)
        self.post('/login',{'username':USER,'password':PASSWORD,'csrf':token,'next':'/'})

def run():
    s=BrowserSession();s.login()
    status,page=s.get('/practice/')
    assert status==200 and '必要基础（默认）' in page and '官方53个编号' in page
    assert '评级/官方点' in page
    first_qid=re.search(r'href="/practice/([a-z]+-\d+)"',page).group(1)
    assert first_qid=='np-01'
    status,next_page=s.get('/practice/next')
    assert status==200 and 'np-01 ·' in next_page
    filtered=int(re.search(r'当前筛选 <b>(\d+)</b> 题',page).group(1))
    assert page.count('<tr>')-1==min(25,filtered)
    status,page2=s.get('/practice/?page=2')
    assert status==200 and page2.count('<tr>')-1==max(0,min(25,filtered-25))
    status,detail=s.get('/practice/pd-49')
    assert status==200 and 'STU-M1-S06.5' in detail
    status,extension=s.get('/practice/?group=student&tier=extension')
    assert status==200 and '扩展' in extension
    status,foundation=s.get('/practice/?group=student&tier=foundation&unmastered=true')
    assert status==200 and '必要基础' in foundation
    status,variant=s.get('/practice/?group=student&tier=variant')
    assert status==200
    status,worker=s.get('/practice/?group=worker')
    assert status==200 and '职工组独有题库尚未登记' in worker
    status,points=s.get('/practice/official')
    assert status==200 and points.count('打开对应Notebook单元')==53
    assert '步骤1 &lt;1&gt;' in points
    links = re.findall(r'href="([^"]+)">打开对应Notebook单元', points)
    assert links
    for link in links:
        spawn = urllib.parse.parse_qs(urllib.parse.urlsplit(link).query)['next'][0]
        target = urllib.parse.parse_qs(urllib.parse.urlsplit(spawn).query)['next'][0]
        assert urllib.parse.urlsplit(target).fragment.startswith('id=')
    status,course=s.get('/courses/day01-numpy-v1-v2-core')
    assert status==200 and '核心与选学拓展' in course and '单元评级' in course
    assert '必要基础' in course or '必考' in course
    print('PASS portal official-rating filters, group separation and 53 sample-point cell links')

if __name__=='__main__':run()
