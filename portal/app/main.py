import csv
import io
import json
import os
import secrets
import sys
import time
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from . import models  # noqa: F401  (register tables)
from .db import Base, SessionLocal, engine
from .rate_limit import limiter
from .security import (ROLES, generate_password, hash_password, valid_username,
                       validate_new_password, verify_password)
from .services.notebook_urls import HUB_ENTRY, clear_hub_cookies, user_lab_file, user_lab_root
from .services.official_alignment import load_alignment, load_module1_points, load_notebook_alignment, question_alignment

BASE = Path(__file__).parent
CURRICULUM_MANIFEST = os.environ.get("CURRICULUM_MANIFEST", "")
templates = Jinja2Templates(directory=str(BASE / "templates"))
from .services import timeutil, ide_auth  # noqa: E402  (the filter registration needs the templates object)

# PostgreSQL/Hub timestamps are stored UTC; the class works in Beijing time, so the UI converts
# explicitly rather than trusting whatever TZ the container happens to run with.
templates.env.filters["local"] = timeutil.to_local
templates.env.filters["local_from_epoch"] = timeutil.to_local_epoch
INTERNAL_TOKEN = os.environ.get("INTERNAL_TOKEN", "")
SECRET_KEY = os.environ["PORTAL_SECRET_KEY"]

app = FastAPI(title="AI Contest Lab 门户", docs_url=None, redoc_url=None, openapi_url=None)

# The stylesheet and any other browser asset must be served by the portal itself: no CDN, no
# network share. Registered before the routes so /static/* never falls into a route match, and the
# link in base.html carries the file's mtime so an updated design is not stuck in a stale browser
# cache (students reload the page, they do not clear it).
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")
templates.env.globals["static_version"] = max(int(p.stat().st_mtime) for p in (BASE / "static").rglob("*") if p.is_file())


# The portal login/password pages and the nginx auth subrequests are the only paths that may answer
# without a live session. /internal/* must answer 401/403 rather than redirect: nginx auth_request
# treats a redirect as an error and would return HTTP 500 to the student.
PASSWORD_GATE_EXEMPT = ("/password", "/logout", "/healthz", "/favicon.ico")
PASSWORD_GATE_PREFIXES = ("/static/", "/internal/")


def gate_exempt(path: str) -> bool:
    return path in PASSWORD_GATE_EXEMPT or path.startswith(PASSWORD_GATE_PREFIXES)


PUBLIC_HTTPS_HOSTS = {h.strip() for h in os.environ.get("PUBLIC_HTTPS_HOSTS", "858144.xyz").split(",") if h.strip()}

# External IDE clients (VS Code / PyCharm / REST) authenticate with a JupyterHub token from
# /hub/token. Teachers set IDE_ENABLED=0 during a formal mock exam; the flag never changes the
# browser experience. The hub address is the internal docker address, never a browser address.
HUB_API_URL = os.environ.get("HUB_API_URL", "http://jupyterhub:8000/hub/api")
IDE_ENABLED = os.environ.get("IDE_ENABLED", "1").strip().lower() not in ("0", "false", "off", "no")

# token denials can arrive from a reconnecting IDE every few seconds; one audit row per reason
# and account per minute is enough for the teacher to notice
_audit_seen = {}


def _public_https(request: Request) -> bool:
    """True when the browser really used HTTPS: only the VPS (the single TLS terminator) adds
    X-Public-Scheme, and we additionally require the Host to be a known public name so a LAN client
    cannot simply send the header. LAN access stays plain http (Secure cookies would break it)."""
    host = (request.headers.get("host") or "").split(":")[0].lower()
    return host in PUBLIC_HTTPS_HOSTS and request.headers.get("x-public-scheme", "").lower() == "https"


@app.middleware("http")
async def session_gate(request: Request, call_next):
    # NOTE: this middleware is registered BEFORE SessionMiddleware, so it runs inside it and can
    # read request.session. Sessions must die when the password is changed/reset or the account is disabled: the session
    # carries the account's nonce and is compared against the database on every request.
    uid = request.session.get("uid")
    nonce = request.session.get("nonce")
    path = request.url.path
    rejected = None
    if uid and not gate_exempt(path):
        db = SessionLocal()
        try:
            user = db.get(models.User, uid)
            if user is None or not user.active or (user.session_nonce and user.session_nonce != nonce):
                rejected = "expired"
            elif user.must_change_password:
                rejected = "password"
        finally:
            db.close()
    if rejected == "expired":
        request.session.clear()
        return RedirectResponse("/?next=" + safe_next(path), status_code=303)
    if rejected == "password" and path != "/":
        return RedirectResponse("/password", status_code=303)

    return await call_next(request)


app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="lax",
                   https_only=os.environ.get("COOKIE_SECURE", "0") == "1", max_age=8 * 3600)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    """Outermost: adds security headers and can see the Set-Cookie written by SessionMiddleware."""
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    resp.headers["Referrer-Policy"] = "same-origin"
    if _public_https(request):
        # the browser reached us over HTTPS (only the VPS terminates TLS): make session cookies Secure
        for cookie in list(resp.headers.getlist("set-cookie")):
            if "secure" not in cookie.lower():
                resp.headers["set-cookie"] = cookie + "; Secure"
    return resp


@app.on_event("startup")
def _init_db() -> None:
    Base.metadata.create_all(engine)
    # Minimal in-place migration (Alembic is on the TODO list): add the session nonce column.
    from sqlalchemy import text
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS session_nonce "
                          "VARCHAR(64) NOT NULL DEFAULT ''"))
        conn.execute(text("UPDATE users SET session_nonce = md5(random()::text) "
                          "WHERE session_nonce = ''"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def audit(db: Session, actor: str, action: str, target: str = "", detail: str = "") -> None:
    db.add(models.AuditLog(actor=actor, action=action, target=target, detail=detail))


def rotate_nonce(user) -> None:
    """Invalidate every existing session of this account (Hub access included, because nginx asks
    the portal for every /hub/ request)."""
    user.session_nonce = secrets.token_urlsafe(16)


def current_user(request: Request, db: Session = Depends(get_db)):
    uid = request.session.get("uid")
    if not uid:
        return None
    user = db.get(models.User, uid)
    if user is None or not user.active or user.session_nonce != request.session.get("nonce"):
        request.session.clear()
        return None
    return user


def csrf_token(request: Request) -> str:
    tok = request.session.get("csrf")
    if not tok:
        tok = secrets.token_urlsafe(24)
        request.session["csrf"] = tok
    return tok


def check_csrf(request: Request, token: str | None) -> None:
    expected = request.session.get("csrf", "")
    if not expected or not token or not secrets.compare_digest(expected, token):
        raise PermissionError("CSRF 校验失败")


def render(request: Request, name: str, user=None, status: int = 200, **ctx):
    ctx.update(request=request, user=user, csrf=csrf_token(request))
    return templates.TemplateResponse(request, name, ctx, status_code=status)


@app.exception_handler(PermissionError)
async def _csrf_error(request: Request, exc: PermissionError):
    return HTMLResponse("<h2>请求无效（CSRF 校验失败），请返回刷新页面后重试。</h2>", status_code=403)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index(request: Request, user=Depends(current_user)):
    if user is None:
        return render(request, "login.html", error=None, next=safe_next(request.query_params.get("next", "/")))
    if user.role in ("teacher", "admin"):
        return RedirectResponse("/teacher/", status_code=303)
    return RedirectResponse("/student/", status_code=303)


@app.post("/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(""), password: str = Form(""),
          csrf: str = Form(""), next: str = Form("/"), db: Session = Depends(get_db)):
    try:
        check_csrf(request, csrf)
    except PermissionError:
        return render(request, "login.html", error="页面已过期，请刷新后重试", status=400)
    uname = username.strip().lower()
    client = request.client.host if request.client else "?"
    if limiter.blocked(f"user:{uname}") or limiter.blocked(f"ip:{client}"):
        return render(request, "login.html", error="登录失败次数过多，请5分钟后再试", status=429)
    user = db.scalar(select(models.User).where(models.User.username == uname))
    if user is None or not user.active or not verify_password(password, user.password_hash):
        limiter.record_failure(f"user:{uname}")
        limiter.record_failure(f"ip:{client}")
        audit(db, uname, "login_fail", detail=client)
        db.commit()
        return render(request, "login.html", error="账号或密码错误，或账号已被禁用", status=401)
    limiter.reset(f"user:{uname}")
    request.session.clear()
    request.session["uid"] = user.id
    request.session["csrf"] = secrets.token_urlsafe(24)
    request.session["username"] = user.username
    if not user.session_nonce:
        user.session_nonce = secrets.token_urlsafe(16)
    request.session["nonce"] = user.session_nonce
    audit(db, uname, "login_ok", detail=client)
    db.commit()
    target = safe_next(next)
    if user.must_change_password:
        target = '/password'
    elif target.startswith(('/user/', '/hub/user/', '/hub/spawn')):
        # A login prompted by an old tab must not lead the new account back to the old user server.
        target = user_lab_root(user.username)
    elif target in ('/hub', '/hub/'):
        target = HUB_ENTRY
    response = RedirectResponse(target, status_code=303)
    clear_hub_cookies(response, user.username)
    return response


@app.post("/logout")
def logout(request: Request, csrf: str = Form("")):
    try:
        check_csrf(request, csrf)
    except PermissionError:
        return RedirectResponse("/", status_code=303)
    name = request.session.get("username", "")
    if name and INTERNAL_TOKEN:
        from .services.hub_logout import stop_own_server
        stopped, reason = stop_own_server(HUB_API_URL, INTERNAL_TOKEN, name)
        if not stopped:
            logging.getLogger("portal.logout").warning("Hub server stop unavailable (%s)", reason)
    request.session.clear()
    resp = RedirectResponse("/", status_code=303)
    clear_hub_cookies(resp, name)
    return resp


@app.get("/password", response_class=HTMLResponse)
def password_page(request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    return render(request, "password.html", user=user, error=None, ok=None)


@app.post("/password", response_class=HTMLResponse)
def password_change(request: Request, old_password: str = Form(""), new_password: str = Form(""),
                    csrf: str = Form(""), user=Depends(current_user), db: Session = Depends(get_db)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    if not verify_password(old_password, user.password_hash):
        return render(request, "password.html", user=user, error="原密码错误", ok=None, status=400)
    err = validate_new_password(new_password)
    if err:
        return render(request, "password.html", user=user, error=err, ok=None, status=400)
    user.password_hash = hash_password(new_password)
    user.must_change_password = False
    rotate_nonce(user)
    request.session["nonce"] = user.session_nonce   # this session survives, all others die
    request.session["username"] = user.username
    audit(db, user.username, "password_change", user.username)
    db.commit()
    return render(request, "password.html", user=user, error=None, ok="密码已修改")


# Module 1 nine-day plan. Published days come from curriculum/manifest.json (the same file the hub
# delivers from); unpublished days are listed as 待发布 so students can see the plan.
MODULE1_PLAN = [("Day01", "NumPy 基础"), ("Day02", "Pandas 基础"),
                ("Day03", "数据质量分析与清洗"), ("Day04", "布尔索引与 IQR 异常值"),
                ("Day05", "特征工程 (apply / lambda / map)"), ("Day06", "Matplotlib 图表"),
                ("Day07", "Seaborn 统计图表"), ("Day08", "编码、标准化、随机森林"),
                ("Day09", "模块一完整限时模拟")]


def load_courses(module: str = "") -> list:
    """Read the shared course manifest. Returns [] when it is missing or broken."""
    if not CURRICULUM_MANIFEST or not os.path.isfile(CURRICULUM_MANIFEST):
        return []
    try:
        sys.path.insert(0, str(BASE.parent / "shared"))
        import course_manifest
        items = course_manifest.load(CURRICULUM_MANIFEST)
    except Exception:  # noqa: BLE001: a broken manifest must not break the student page
        return []
    return [c for c in items if not module or c.get("module") == module]


def courses_for_user(user) -> list:
    """Role-scoped curriculum: worker accounts only see worker/shared taskbook releases."""
    from .services.course_access import visible_courses
    return visible_courses(load_courses(), user.role)


def _lab_link(user, course) -> str:
    """One click into the first course notebook (the Hub starts the server if needed)."""
    from urllib.parse import quote
    return "/courses/" + quote(course["release_id"], safe="")


def course_schedule(user) -> list:
    """(day label, title, status, notebook link) for the student home page."""
    courses = [c for c in courses_for_user(user) if c.get("module") == "module1"]
    from .services.course_selection import module1_course_by_day
    by_day = module1_course_by_day(courses)
    rows = []
    for label, title in MODULE1_PLAN:
        day = int(label[4:])
        course = by_day.get(day)
        if course:
            rows.append((label, course.get("title") or title, "已发布", _lab_link(user, course)))
        else:
            rows.append((label, title, "待发布", ""))
    return rows


def published_training(user, module: str) -> list:
    """Published module 2/3 lesson links; returns only entries present in manifest."""
    rows = []
    for course in (c for c in courses_for_user(user) if c.get("module") == module):
        if not course.get("day"):
            continue
        rows.append((course.get("day"), course.get("title", ""), course.get("estimated_minutes", 0),
                     course.get("difficulty", ""), _lab_link(user, course)))
    return sorted(rows, key=lambda row: row[0])


@app.get("/courses/", response_class=HTMLResponse)
def courses_page(request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    courses = sorted(courses_for_user(user), key=lambda c: (0 if c.get("module") == "module1" else
                     1 if c.get("module") == "module3" else 2, c.get("day", 0)))
    return render(request, "courses.html", user=user, courses=courses)


@app.get("/courses/{release_id}", response_class=HTMLResponse)
def course_detail(release_id: str, request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    course = next((c for c in courses_for_user(user) if c.get("release_id") == release_id), None)
    if course is None:
        raise HTTPException(status_code=404)
    notebooks = []
    for name in course.get("notebooks", []):
        # Manifest can contain nested assets, but only list relative .ipynb paths.
        if (not isinstance(name, str) or not name.endswith(".ipynb") or name.startswith("/")
                or "\\" in name or any(p in ("", ".", "..") for p in name.split("/"))):
            continue
        path = course["destination"] + "/" + name
        alignment=load_notebook_alignment().get(f"{release_id}/{name}",{})
        notebooks.append({"name": name, "url": user_lab_file(user.username,path),"alignment":alignment})
    from .services import course_materials
    root = os.environ.get("COURSE_MATERIALS_DIR", "")
    materials = course_materials.list_for(root, release_id, user.role in ("teacher", "admin")) if root else []
    inline_replacement = next((c for c in load_courses("module1")
                               if c.get("release_id") == "day06-matplotlib-v2-inline"), None)
    if release_id != "day06-matplotlib":
        inline_replacement = None
    return render(request, "course_detail.html", user=user, course=course, notebooks=notebooks,
                  materials=materials, inline_replacement=inline_replacement)


@app.post("/courses/{release_id}/materials")
def upload_course_material(release_id: str, request: Request, document: UploadFile = File(...),
                           visibility: str = Form("student"), csrf: str = Form(""),
                           user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    if user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403)
    check_csrf(request, csrf)
    if not any(c.get("release_id") == release_id for c in load_courses()):
        raise HTTPException(status_code=404)
    root = os.environ.get("COURSE_MATERIALS_DIR", "")
    if not root:
        raise HTTPException(status_code=503, detail="课件存储未配置")
    from .services import course_materials
    try:
        course_materials.save(root, release_id, document.file, document.filename, visibility, user.username)
    except course_materials.MaterialError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        document.file.close()
    return RedirectResponse(f"/courses/{release_id}", status_code=303)


@app.get("/courses/{release_id}/materials/{item_id}")
def download_course_material(release_id: str, item_id: str, request: Request,
                             user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    if not any(c.get("release_id") == release_id for c in load_courses()):
        raise HTTPException(status_code=404)
    from .services import course_materials
    root = os.environ.get("COURSE_MATERIALS_DIR", "")
    found = course_materials.get(root, release_id, item_id) if root else None
    if not found:
        raise HTTPException(status_code=404)
    meta, path = found
    if meta["visibility"] == "teacher" and user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=404)
    media = "application/pdf" if meta["type"] == "pdf" else "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    disposition = "inline" if meta["type"] == "pdf" else "attachment"
    return FileResponse(path, media_type=media, filename=meta["name"], content_disposition_type=disposition,
                        headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff",
                                 "Content-Security-Policy": "sandbox; default-src 'none'"})


def _student_resource_alert():
    """Expose only an aggregate current admission warning; no usernames/container IDs."""
    path = os.environ.get("RESOURCE_STATUS_FILE", "")
    try:
        with open(path, encoding="utf-8") as f:
            snapshot = json.load(f)
        if time.time() - float(snapshot.get("observed_at", 0)) > 600:
            return "资源快照过期；新环境启动状态请联系教师确认。"
        if snapshot.get("disk_critical"):
            pct = snapshot.get("disk", {}).get("used_percent_including_reserved", "?")
            return f"宿主机磁盘已达临界水位（{pct}%）；为保护学生文件，暂时暂停新的Notebook启动，已运行环境不受影响。请联系教师/管理员。"
        if snapshot.get("memory_available_mb", 10**9) < int(os.environ.get("MIN_HOST_MEMORY_AVAILABLE_MB", "4096")):
            return "宿主机可用内存不足，暂时无法启动新的Notebook；请联系教师。"
        return ""
    except Exception:
        return ""


@app.get("/student/", response_class=HTMLResponse)
def student_home(request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    courses = load_courses()
    if user.role == "worker":
        worker_courses = courses_for_user(user)
        return render(request, "worker_home.html", user=user,
                      courses=sorted(worker_courses, key=lambda c: (c.get("module", ""), c.get("day", 0))))
    courses = courses_for_user(user)
    samples = [{"title": c.get("title", ""), "module": c.get("module", ""),
                "minutes": c.get("estimated_minutes", 0), "difficulty": c.get("difficulty", ""),
                "kp": ", ".join(c.get("knowledge_points", [])[:6]),
                "link": _lab_link(user, c)} for c in courses if not c.get("day")]
    # The bank is imported on startup or by the explicit administrative refresh command only.
    # A page view must never perform hundreds of upserts or change question versions.
    with SessionLocal() as db:
        bank = {"total": db.scalar(select(func.count()).select_from(models.Question)) or 0}
        assignments = list(db.scalars(select(models.LearningAssignment).where(
            models.LearningAssignment.user_id == user.id).order_by(
            models.LearningAssignment.completed, models.LearningAssignment.assigned_at.desc())))
        action_filter = (models.PracticeAction.user_id == user.id, models.PracticeAction.action == "submit")
        submissions = db.scalar(select(func.count()).select_from(models.PracticeAction).where(*action_filter)) or 0
        independent = db.scalar(select(func.count()).select_from(models.PracticeAction).where(
            *action_filter, models.PracticeAction.independent.is_(True))) or 0
        due = db.scalar(select(func.count()).select_from(models.ReviewState).where(
            models.ReviewState.user_id == user.id, models.ReviewState.state != "mastered",
            models.ReviewState.due_at <= datetime.now(timezone.utc))) or 0
        assignment_count = db.scalar(select(func.count()).select_from(models.HomeworkAssignment).where(
            models.HomeworkAssignment.student_id == user.id)) or 0
        course_by_id = {c.get("release_id"): c for c in courses}
        assigned = [{"course": course_by_id[a.release_id], "completed": a.completed}
                    for a in assignments if a.release_id in course_by_id]
        stats = {"submitted": submissions, "independent": independent, "due": due,
                 "assigned": len(assigned), "completed": sum(bool(a["completed"]) for a in assigned),
                 "tasks": assignment_count}
    return render(request, "student_home.html", user=user, schedule=course_schedule(user), bank=bank,
                  assigned=assigned, stats=stats, assignment_count=assignment_count,
                  resource_alert=_student_resource_alert(),
                  module2_courses=published_training(user, "module2"),
                  module3_courses=published_training(user, "module3"),
                  sample_courses=samples, lab_root=user_lab_root(user.username))


@app.get("/student/connect", response_class=HTMLResponse)
def student_connect(request: Request, user=Depends(current_user)):
    """Remote IDE connection help: the student's own server address, whether it is running, and
    where to create/revoke a JupyterHub token. The platform never shows or stores the token."""
    if user is None:
        return RedirectResponse("/", status_code=303)
    scheme = "https" if _public_https(request) else "http"
    host = request.headers.get("host") or os.environ.get("SERVER_HOST", "localhost")
    hub_self = _hub_self(request.headers.get("cookie", ""))
    state, running_url = "unknown", ""
    if hub_self is not None and hub_self.get("name") == user.username:
        if hub_self.get("server"):
            state, running_url = "running", str(hub_self["server"])
        elif hub_self.get("pending"):
            state = "spawning"
        else:
            state = "stopped"
    return render(request, "student_connect.html", user=user, ide_enabled=IDE_ENABLED,
                  server_base=f"{scheme}://{host}/user/{user.username}/", running_url=running_url,
                  state=state, lab_link=user_lab_root(user.username),
                  token_page="/hub/login?next=%2Fhub%2Ftoken", last_activity=hub_self.get("last_activity", "")
                  if hub_self else "")


ROLE_LABEL = {"student": "学生组选手", "worker": "职工组选手", "teacher": "教师", "admin": "管理员"}


QUESTION_BANK_FILE = os.environ.get("QUESTION_BANK_FILE", "")


def import_question_bank() -> dict:
    """Load curriculum/question_bank/bank.json into the database (idempotent).

    The file is validated inside the notebook image by tools/check_question_bank.py before it is
    shipped, so the portal only needs to store it; a missing/broken file never breaks the portal.
    """
    path = QUESTION_BANK_FILE
    if not path or not os.path.exists(path):
        return {"status": "missing", "path": path}
    try:
        raw = open(path, encoding="utf-8").read()
        data = json.loads(raw)
    except Exception as exc:  # noqa: BLE001
        return {"status": "broken", "error": str(exc)[:200]}
    import hashlib
    h = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    with SessionLocal() as db:
        added = updated = 0
        for item in data.get("questions", []):
            row = db.get(models.Question, item["id"])
            payload = dict(day=item["day"], topic=item["topic"], kind=item["kind"],
                           level=item.get("level", "基础"), code=item["code"], answer=item["answer"],
                           expected=item.get("expected") or "",
                           accepted=json.dumps(item.get("accepted") or [item["answer"]], ensure_ascii=False),
                           why=item.get("why", ""), bank_hash=h)
            if row is None:
                db.add(models.Question(qid=item["id"], **payload))
                added += 1
            elif row.bank_hash != h or row.code != payload["code"]:
                for k, v in payload.items():
                    setattr(row, k, v)
                updated += 1
        db.commit()
    return {"status": "ok", "added": added, "updated": updated, "total": len(data.get("questions", []))}


@app.on_event("startup")
def _load_bank() -> None:
    import_question_bank()


def grade(q_row, given: str) -> bool:
    """Formatting-tolerant, non-executing comparison for the online practice bank."""
    try:
        accepted = json.loads(q_row.accepted or "[]")
    except Exception:  # noqa: BLE001
        accepted = []
    from .services.grading import accepted_blank, practice_answer_matches
    choices = accepted + [q_row.answer]
    if q_row.kind == "blank":
        return accepted_blank(given, choices)
    return practice_answer_matches(given, choices)


def _question_ctx(q_row) -> dict:
    return {"qid": q_row.qid, "day": q_row.day, "topic": q_row.topic, "kind": q_row.kind,
            "level": q_row.level, "code": q_row.code,
            "prompt": "这段代码会输出什么？把输出原样写进答案框。" if q_row.kind == "output"
            else "把代码中的 ____ 补成完整、能运行的代码（只写空里缺的部分）。",
            "blank_hint": "代码里有一个 ____。" if q_row.kind == "blank" else ""}


def _apply_practice_alignment_filters(stmt, Q, A, user, alignment, group, tier, unmastered, mistakes):
    if alignment:
        group_ids=[qid for qid,meta in alignment.items() if meta.get('group')==group]
        stmt=stmt.where(Q.qid.in_(group_ids))
        if tier:
            accepted_tiers={'必考','高频'} if tier=='mandatory' else {
                'high':'高频','foundation':'必要基础','variant':'变式强化','extension':'扩展','review':'待审核'
            }.get(tier,{tier})
            tier_ids=[qid for qid,meta in alignment.items() if meta.get('group')==group and meta.get('rating') in accepted_tiers]
            stmt=stmt.where(Q.qid.in_(tier_ids))
    if unmastered:
        mastered=select(models.ReviewState.qid).where(models.ReviewState.user_id==user.id,
                                                       models.ReviewState.state=='mastered')
        stmt=stmt.where(Q.qid.not_in(mastered))
    if mistakes:
        wrong=select(A.qid).where(A.user_id==user.id,A.action=='submit',A.correct.is_(False))
        right=select(A.qid).where(A.user_id==user.id,A.action=='submit',A.correct.is_(True))
        stmt=stmt.where(Q.qid.in_(wrong),Q.qid.not_in(right))
    return stmt


@app.get("/practice/", response_class=HTMLResponse)
def practice_list(request: Request, day: int = 0, topic: str = "", level: str = "",
                  tier: str = "foundation", group: str = "student", unmastered: bool = False,
                  mistakes: bool = False, page: int = 1, user=Depends(current_user)):
    if user is None:return RedirectResponse("/", status_code=303)
    if group not in {'student','worker'}:group='worker' if user.role == 'worker' else 'student'
    elif user.role == 'worker':group='worker'
    alignment=load_alignment()
    with SessionLocal() as db:
        Q,A=models.Question,models.PracticeAction
        stmt=select(Q)
        if day:stmt=stmt.where(Q.day==day)
        if topic:stmt=stmt.where(Q.topic==topic)
        if level:stmt=stmt.where(Q.level==level)
        if alignment:stmt=_apply_practice_alignment_filters(stmt,Q,A,user,alignment,group,tier,unmastered,mistakes)
        matched=list(db.scalars(stmt))
        order_map={qid:meta.get('training_order',10**12) for qid,meta in alignment.items()}
        matched.sort(key=lambda q:(order_map.get(q.qid,10**12),q.qid))
        filtered_total=len(matched)
        page_size=25;pages=max(1,(filtered_total+page_size-1)//page_size);page=max(1,min(page,pages))
        questions=matched[(page-1)*page_size:page*page_size]
        ids=[q.qid for q in questions]
        status=db.execute(select(A.qid,func.max(case((A.correct.is_(True),1),else_=0)).label('best'))
                          .where(A.user_id==user.id,A.action=='submit',A.qid.in_(ids)).group_by(A.qid))
        best={qid:bool(ok) for qid,ok in status}
        done=db.scalar(select(func.count(func.distinct(A.qid))).where(A.user_id==user.id,A.action=='submit')) or 0
        correct=db.scalar(select(func.count(func.distinct(A.qid))).where(A.user_id==user.id,A.action=='submit',A.correct.is_(True))) or 0
        total=db.scalar(select(func.count()).select_from(Q)) or 0
        days=list(db.scalars(select(Q.day).distinct().order_by(Q.day)))
        topics=list(db.scalars(select(Q.topic).distinct().order_by(Q.topic)))
        levels=list(db.scalars(select(Q.level).distinct().order_by(Q.level)))
        rows=[]
        for q in questions:
            ctx=_question_ctx(q);ctx['state']='对' if best.get(q.qid) else ('错' if q.qid in best else '未做')
            ctx['alignment']=question_alignment(q.qid) if alignment else {}
            rows.append(ctx)
        return render(request,'practice_list.html',user=user,rows=rows,days=days,topics=topics,levels=levels,
            day=day,topic=topic,level=level,tier=tier,group=group,unmastered=unmastered,mistakes=mistakes,
            page=page,pages=pages,filtered_total=filtered_total,done=done,total=total,correct=correct,
            alignment_available=bool(alignment),worker_available=any(m.get('group')=='worker' for m in alignment.values()))


@app.get("/practice/official", response_class=HTMLResponse)
def practice_official_points(request: Request, user=Depends(current_user)):
    if user is None:return RedirectResponse('/',status_code=303)
    if user.role == "worker":
        raise HTTPException(status_code=404)
    manifest=Path(CURRICULUM_MANIFEST) if CURRICULUM_MANIFEST else None
    points=load_module1_points()
    if manifest and points:
        try:
            releases={r['release_id']:r for r in json.loads(manifest.read_text(encoding='utf-8')).get('releases',[])}
            release=releases.get('sample-student-m1-v1-v2-inline',{})
            for point in points:
                path=f"{release.get('destination','')}/{Path(point.get('notebook','')).name}"
                point['notebook_url']=user_lab_file(user.username,path,fragment=f"id={point.get('cell_id','')}")
        except Exception:
            for point in points:point['notebook_url']=''
    return render(request,'practice_official_points.html',user=user,points=points,point_count=len(points))


@app.get("/practice/next", response_class=HTMLResponse)
def practice_next(request: Request, day: int = 0, topic: str = "", tier: str='foundation', group: str='student',
                  unmastered: bool=False, mistakes: bool=False, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    with SessionLocal() as db:
        tried = select(models.PracticeAction.qid).where(
            models.PracticeAction.user_id == user.id, models.PracticeAction.action == "submit")
        stmt = select(models.Question).where(models.Question.qid.not_in(tried))
        if day:
            stmt = stmt.where(models.Question.day == day)
        if topic:stmt=stmt.where(models.Question.topic==topic)
        alignment=load_alignment()
        if group not in {'student','worker'}:group='worker' if user.role == 'worker' else 'student'
        elif user.role == 'worker':group='worker'
        if alignment:stmt=_apply_practice_alignment_filters(stmt,models.Question,models.PracticeAction,user,alignment,group,tier,unmastered,mistakes)
        candidates=list(db.scalars(stmt))
        if alignment:
            order={qid:meta.get('training_order',10**12) for qid,meta in alignment.items()}
            candidates.sort(key=lambda item:(order.get(item.qid,10**12),item.qid))
        else:
            candidates.sort(key=lambda item:item.qid)
        q=candidates[0] if candidates else None
        if q:
            return RedirectResponse(f"/practice/{q.qid}", status_code=303)
    return RedirectResponse("/practice/")


@app.get("/practice/mistakes", response_class=HTMLResponse)
def practice_mistakes(request: Request, user=Depends(current_user)):
    """错题本: 错过并且还没做对的题。"""
    if user is None:
        return RedirectResponse("/", status_code=303)
    with SessionLocal() as db:
        # Only current account ID-bound states are exposed. Legacy username-only records are
        # retained in the database but cannot safely be attributed after account recreation.
        results = db.execute(select(models.ReviewState, models.Question).join(
            models.Question, models.Question.qid == models.ReviewState.qid).where(
            models.ReviewState.user_id == user.id, models.ReviewState.state == "new")
            .order_by(models.ReviewState.qid))
        rows = []
        for _,q in results:
            if not _question_visible_to_role(q.qid, user.role):
                continue
            ctx=_question_ctx(q);ctx['alignment']=question_alignment(q.qid);rows.append(ctx)
        return render(request, "practice_mistakes.html", user=user, rows=rows)


def _question_visible_to_role(qid: str, role: str) -> bool:
    if role in ("teacher", "admin"):
        return True
    alignment = question_alignment(qid)
    group = alignment.get("group", "student")
    return group == ("worker" if role == "worker" else "student")


@app.get("/practice/{qid}", response_class=HTMLResponse)
def practice_question(request: Request, qid: str, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    with SessionLocal() as db:
        q = db.get(models.Question, qid)
        if q is None or not _question_visible_to_role(qid, user.role):
            raise HTTPException(status_code=404)
        # Username-only historical records are not safe to expose to a recreated account.
        history = list(db.scalars(select(models.PracticeAction)
                                  .where(models.PracticeAction.user_id == user.id,
                                         models.PracticeAction.qid == qid,
                                         models.PracticeAction.action == "submit")
                                  .order_by(models.PracticeAction.created_at.desc(), models.PracticeAction.id.desc())
                                  .limit(5)))
        # Independent practice never reveals answers merely because an answer was wrong.
        # Learning-mode answer display requires an explicit CSRF-protected POST and is kept
        # in the signed session for this question only. Feedback comes from stored attempts,
        # not attacker-controlled query parameters.
        reveal = request.session.pop("practice_reveal", "") == qid
        requested_hint = request.session.pop("practice_hint", {})
        hint = ""
        if requested_hint.get("qid") == qid:
            hint = {
                1: f"先复习知识点：{q.topic}。",
                2: "检查题目中对象的类型、所需返回值，以及函数或参数在代码中的位置。",
                3: "相似思路：先在 Notebook 中用一个最小示例验证输入、输出和边界条件，再填写本题。",
            }.get(requested_hint.get("level"), "")
        latest = history[0] if history else None
        qctx=_question_ctx(q);qctx['alignment']=question_alignment(qid)
        return render(request, "practice_question.html", user=user, q=qctx,
                      answer=q.answer if reveal else "", why=q.why if reveal else "",
                      feedback=("正确" if latest.correct else "不对，请再试一次") if latest else "",
                      correct="1" if latest and latest.correct else "0", history=history[:5], hint=hint)


@app.post("/practice/{qid}", response_class=HTMLResponse)
def practice_submit(qid: str, request: Request, answer: str = Form(""), csrf: str = Form(""),
                    user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    with SessionLocal() as db:
        q = db.get(models.Question, qid)
        if q is None or not _question_visible_to_role(qid, user.role):
            raise HTTPException(status_code=404)
        ok = grade(q, answer)
        db.add(models.PracticeAttempt(username=user.username, qid=qid, given=answer[:500], correct=ok))
        # Legacy attempts have unknown hint status; never backfill them as independent. A new
        # submission is assisted if a hint/reveal happened since the previous new submission.
        last_submit = db.scalar(select(func.max(models.PracticeAction.id)).where(
            models.PracticeAction.user_id == user.id, models.PracticeAction.qid == qid,
            models.PracticeAction.action == "submit")) or 0
        assisted = db.scalar(select(models.PracticeAction.id).where(
            models.PracticeAction.user_id == user.id, models.PracticeAction.qid == qid,
            models.PracticeAction.id > last_submit,
            models.PracticeAction.action.in_(("hint1", "hint2", "hint3", "answer"))).limit(1)) is not None
        db.add(models.PracticeAction(user_id=user.id, qid=qid, action="submit",
                                     correct=ok, independent=bool(ok and not assisted)))
        state = db.get(models.ReviewState, (user.id, qid))
        now = datetime.now(timezone.utc)
        if state is None:
            state = models.ReviewState(user_id=user.id, qid=qid, state="new", streak=0, due_at=now)
            db.add(state)
        if not ok:
            state.state, state.streak, state.due_at = "new", 0, now
        elif assisted:
            state.state, state.streak, state.due_at = "corrected", 0, now
        elif state.state == "new":
            # The first unassisted correction starts today's review; re-answering this same
            # question does not prove mastery. Advancement requires a same-topic variant.
            state.streak, state.state, state.due_at = 1, "corrected", now
        state.updated_at = now

        challenge = request.session.pop("review_challenge", {})
        if challenge.get("variant") == qid and challenge.get("source") != qid:
            source_id = challenge.get("source", "")
            source = db.get(models.ReviewState, (user.id, source_id))
            source_q = db.get(models.Question, source_id)
            # Recheck due time/topic at submission, not just when the link was generated.
            if source and source_q and source_q.topic == q.topic and source.state != "mastered" and source.due_at <= now:
                if ok and not assisted:
                    source.streak = (source.streak or 0) + 1
                    if source.streak >= 5:
                        source.state, source.due_at = "mastered", now
                    else:
                        source.state = "corrected" if source.streak == 1 else "review_passed"
                        source.due_at = now + timedelta(days=(0, 1, 3, 7)[source.streak - 1])
                else:
                    source.state, source.streak, source.due_at = "corrected", 0, now
                source.updated_at = now
        db.commit()
    return RedirectResponse(f"/practice/{qid}", status_code=303)


@app.post("/practice/{qid}/answer")
def practice_reveal_answer(qid: str, request: Request, csrf: str = Form(""),
                           user=Depends(current_user)):
    """Explicit self-study reveal; this is not a timed-test or exam endpoint."""
    if user is None:
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    with SessionLocal() as db:
        if db.get(models.Question, qid) is None:
            raise HTTPException(status_code=404)
        db.add(models.PracticeAction(user_id=user.id, qid=qid, action="answer"))
        db.commit()
    request.session["practice_reveal"] = qid
    return RedirectResponse(f"/practice/{qid}", status_code=303)


@app.post("/practice/{qid}/hint")
def practice_hint(qid: str, request: Request, level: int = Form(...), csrf: str = Form(""),
                  user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    if level not in (1, 2, 3):
        raise HTTPException(status_code=400)
    with SessionLocal() as db:
        q = db.get(models.Question, qid)
        if q is None:
            raise HTTPException(status_code=404)
        if level > 1 and db.scalar(select(models.PracticeAction.id).where(
                models.PracticeAction.user_id == user.id, models.PracticeAction.qid == qid,
                models.PracticeAction.action == f"hint{level - 1}").limit(1)) is None:
            raise HTTPException(status_code=400, detail="请先查看上一级提示")
        db.add(models.PracticeAction(user_id=user.id, qid=qid, action=f"hint{level}"))
        db.commit()
    request.session["practice_hint"] = {"qid": qid, "level": level}
    return RedirectResponse(f"/practice/{qid}", status_code=303)


@app.post("/review/{source_id}/start")
def start_review_variant(source_id: str, request: Request, csrf: str = Form(""),
                         user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    with SessionLocal() as db:
        source = db.get(models.ReviewState, (user.id, source_id))
        question = db.get(models.Question, source_id)
        now = datetime.now(timezone.utc)
        if source is None or question is None:
            raise HTTPException(status_code=404)
        if source.state == "mastered" or source.due_at > now:
            raise HTTPException(status_code=409, detail="当前题目尚未到复习时间")
        variants = list(db.scalars(select(models.Question.qid).where(
            models.Question.topic == question.topic, models.Question.qid != source_id)
            .order_by(models.Question.qid)))
        if not variants:
            raise HTTPException(status_code=409, detail="此知识点暂无可用变式题，请联系教师")
        variant = variants[(source.streak or 0) % len(variants)]
    request.session["review_challenge"] = {"source": source_id, "variant": variant}
    return RedirectResponse(f"/practice/{variant}", status_code=303)


@app.get("/review/", response_class=HTMLResponse)
def review_queue(request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    with SessionLocal() as db:
        rows = list(db.execute(select(models.ReviewState, models.Question).join(
            models.Question, models.Question.qid == models.ReviewState.qid).where(
            models.ReviewState.user_id == user.id).order_by(models.ReviewState.due_at,
                                                            models.ReviewState.qid)))
        now = datetime.now(timezone.utc)
        items = [{"qid": q.qid, "topic": q.topic, "state": state.state,
                  "due_at": state.due_at, "due": state.due_at <= now, "streak": state.streak}
                 for state, q in rows if _question_visible_to_role(q.qid, user.role)]
    return render(request, "review.html", user=user, items=items)


@app.get("/teacher/learning", response_class=HTMLResponse)
def teacher_learning(request: Request, user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    students = list(db.scalars(select(models.User).where(models.User.role.in_(("student", "worker")), models.User.active.is_(True))
                               .order_by(models.User.username)))
    assignments = list(db.scalars(select(models.LearningAssignment).order_by(models.LearningAssignment.assigned_at.desc())))
    courses = [c for c in load_courses() if c.get("day")]
    titles = {c["release_id"]: c["title"] for c in courses}
    names = {s.id: s.display_name or s.username for s in students}
    rows = [{"user_id": a.user_id, "student": names[a.user_id], "release_id": a.release_id,
             "title": titles.get(a.release_id, a.release_id), "completed": a.completed}
            for a in assignments if a.user_id in names]
    return render(request, "teacher_learning.html", user=user, students=students, courses=courses, rows=rows)


@app.post("/teacher/learning")
def teacher_learning_assign(request: Request, student_id: int = Form(...), release_id: str = Form(...),
                            csrf: str = Form(""), user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        raise HTTPException(status_code=403)
    check_csrf(request, csrf)
    student = db.get(models.User, student_id)
    if not student or not student.active or student.role not in ("student", "worker"):
        raise HTTPException(status_code=404)
    course = next((c for c in load_courses() if c.get("release_id") == release_id and c.get("day")), None)
    if course is None or (student.role == "worker" and "worker" not in course.get("groups", [])):
        raise HTTPException(status_code=404)
    assignment = db.get(models.LearningAssignment, (student_id, release_id))
    if assignment is None:
        assignment = models.LearningAssignment(user_id=student_id, release_id=release_id,
                                               assigned_by=user.username, completed=False)
        db.add(assignment)
    audit(db, user.username, "course_assign", str(student_id), release_id)
    db.commit()
    return RedirectResponse("/teacher/learning", status_code=303)


@app.post("/teacher/learning/verify")
def teacher_learning_verify(request: Request, student_id: int = Form(...), release_id: str = Form(...),
                            csrf: str = Form(""), user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        raise HTTPException(status_code=403)
    check_csrf(request, csrf)
    student = db.get(models.User, student_id)
    assignment = db.get(models.LearningAssignment, (student_id, release_id))
    if not student or student.role not in ("student", "worker") or not student.active or assignment is None:
        raise HTTPException(status_code=404)
    assignment.completed = True
    assignment.verified_at = datetime.now(timezone.utc)
    audit(db, user.username, "course_verify", str(student_id), release_id)
    db.commit()
    return RedirectResponse("/teacher/learning", status_code=303)


def _assignment_snapshot(release_ids):
    entries = {c["release_id"]: c for c in load_courses()}
    missing = [rid for rid in release_ids if rid not in entries]
    if missing:
        raise HTTPException(status_code=400, detail=f"课程未发布：{', '.join(missing)}")
    return [{"release_id": rid, "version": entries[rid].get("version", "1"),
             "checksum": (entries[rid].get("checksum") or {}).get("value", ""),
             "title": entries[rid].get("title", ""),
             "destination": entries[rid]["destination"],
             "notebooks": entries[rid].get("notebooks", [])} for rid in release_ids]


def _assignment_resources_current(assignment):
    try:
        old = json.loads(assignment.resource_snapshot or "[]")
        new = {x["release_id"]: x for x in _assignment_snapshot(
            [x["release_id"] for x in old])}
        return all(new[x["release_id"]]["checksum"] == x.get("checksum") for x in old)
    except Exception:
        return False


def _clean_csv(value):
    text = str(value or "")
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@app.get("/assignments/", response_class=HTMLResponse)
def student_assignments(request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    with SessionLocal() as db:
        assignments = list(db.scalars(select(models.HomeworkAssignment).where(
            models.HomeworkAssignment.student_id == user.id).order_by(models.HomeworkAssignment.created_at.desc())))
        rows = []
        for a in assignments:
            session = db.get(models.ExamSession, (a.id, user.id))
            count = db.scalar(select(func.count()).select_from(models.AssignmentSubmission).where(
                models.AssignmentSubmission.assignment_id == a.id,
                models.AssignmentSubmission.student_id == user.id)) or 0
            rows.append({"assignment": a, "session": session, "submissions": count,
                         "resources_current": _assignment_resources_current(a)})
    return render(request, "assignments.html", user=user, rows=rows, teacher=False)


@app.post("/assignments/{assignment_id}/start")
def start_practice_exam(assignment_id: str, request: Request, csrf: str = Form(""),
                        user=Depends(current_user), db: Session = Depends(get_db)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    assignment = db.get(models.HomeworkAssignment, assignment_id)
    if assignment is None or assignment.student_id != user.id:
        raise HTTPException(status_code=404)
    if assignment.mode != "practice_exam" or assignment.duration_minutes != 180:
        raise HTTPException(status_code=400)
    if not _assignment_resources_current(assignment):
        raise HTTPException(status_code=409, detail="试卷引用课程版本已变化；请联系教师重新发布")
    session = db.get(models.ExamSession, (assignment.id, user.id))
    if session is None:
        now = datetime.now(timezone.utc)
        session = models.ExamSession(assignment_id=assignment.id, student_id=user.id,
                                     started_at=now, deadline_at=now+timedelta(minutes=180), status="running")
        db.add(session); db.commit()
    elif session.status != "running" or session.deadline_at <= datetime.now(timezone.utc):
        if session.status == "running": session.status = "expired"
        db.commit()
        raise HTTPException(status_code=409, detail="考试时间已结束")
    return RedirectResponse(f"/assignments/{assignment.id}", status_code=303)


@app.get("/assignments/{assignment_id}", response_class=HTMLResponse)
def student_assignment_detail(assignment_id: str, request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    with SessionLocal() as db:
        assignment = db.get(models.HomeworkAssignment, assignment_id)
        if assignment is None or assignment.student_id != user.id:
            raise HTTPException(status_code=404)
        session = db.get(models.ExamSession, (assignment.id, user.id))
        if session and session.status == "running" and session.deadline_at <= datetime.now(timezone.utc):
            session.status = "expired"; db.commit()
        submissions = list(db.scalars(select(models.AssignmentSubmission).where(
            models.AssignmentSubmission.assignment_id == assignment.id,
            models.AssignmentSubmission.student_id == user.id)
            .order_by(models.AssignmentSubmission.version_no.desc())))
        submission_rows = [{"row": s, "files": json.loads(s.metadata_json or "[]")} for s in submissions]
        latest_grade = None
        if submissions:
            latest_grade = db.scalar(select(models.AssignmentGrade).where(
                models.AssignmentGrade.submission_id == submissions[0].id)
                .order_by(models.AssignmentGrade.graded_at.desc()).limit(1))
    resources = json.loads(assignment.resource_snapshot or "[]")
    current = _assignment_resources_current(assignment)
    now = datetime.now(timezone.utc)
    overdue = bool(assignment.due_at and assignment.due_at <= now) or bool(
        session and session.status in ("expired", "submitted"))
    return render(request, "assignment_detail.html", user=user, assignment=assignment,
                  session=session, submissions=submission_rows, latest_grade=latest_grade,
                  resources=resources, resources_current=current, overdue=overdue)


@app.post("/assignments/{assignment_id}/submit")
def submit_assignment(assignment_id: str, request: Request, csrf: str = Form(""),
                      files: list[UploadFile] = File(...), user=Depends(current_user),
                      db: Session = Depends(get_db)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    assignment = db.get(models.HomeworkAssignment, assignment_id)
    if assignment is None or assignment.student_id != user.id:
        raise HTTPException(status_code=404)
    if not _assignment_resources_current(assignment):
        raise HTTPException(status_code=409, detail="课程版本已变化，提交已暂停；请联系教师")
    now = datetime.now(timezone.utc)
    session = db.get(models.ExamSession, (assignment.id, user.id))
    if assignment.mode == "practice_exam":
        if session is None or session.status != "running" or session.deadline_at <= now:
            if session and session.status == "running": session.status = "expired"
            db.commit()
            raise HTTPException(status_code=409, detail="练习模拟考试尚未开始或已到截止时间")
    elif assignment.due_at and assignment.due_at <= now:
        raise HTTPException(status_code=409, detail="作业已超过截止时间")
    try:
        # Serialize per student ID to allocate monotonic immutable snapshot versions.
        db.scalar(select(models.User).where(models.User.id == user.id).with_for_update())
        latest = db.scalar(select(func.max(models.AssignmentSubmission.version_no)).where(
            models.AssignmentSubmission.assignment_id == assignment.id,
            models.AssignmentSubmission.student_id == user.id)) or 0
        from .services import submissions as submission_store
        root = os.environ.get("ASSIGNMENT_FILES_DIR", "")
        if not root:
            raise HTTPException(status_code=503, detail="作业存储未配置")
        snapshot_id, snapshot_path, metadata = submission_store.store_snapshot(
            root, user.id, assignment.id, latest+1, [(f.filename, f.file) for f in files])
        row = models.AssignmentSubmission(id=snapshot_id, assignment_id=assignment.id,
            student_id=user.id, version_no=latest+1,
            snapshot_path=os.path.relpath(snapshot_path, root),
            metadata_json=json.dumps(metadata, ensure_ascii=False))
        db.add(row)
        audit(db, user.username, "assignment_submit", assignment.id, f"version={latest+1};files={len(metadata)}")
        if session and assignment.mode == "practice_exam":
            session.status, session.submitted_at = "submitted", now
        db.commit()
    except submission_store.SubmissionError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        for f in files: f.file.close()
    return RedirectResponse(f"/assignments/{assignment.id}", status_code=303)


@app.get("/assignments/{assignment_id}/files/{submission_id}/{stored_name}")
def download_own_submission(assignment_id: str, submission_id: str, stored_name: str,
                            request: Request, user=Depends(current_user), db: Session = Depends(get_db)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    assignment = db.get(models.HomeworkAssignment, assignment_id)
    sub = db.get(models.AssignmentSubmission, submission_id)
    if not assignment or assignment.student_id != user.id or not sub or sub.assignment_id != assignment_id or sub.student_id != user.id:
        raise HTTPException(status_code=404)
    from .services import submissions as submission_store
    root = os.environ.get("ASSIGNMENT_FILES_DIR", "")
    path = submission_store.safe_file(os.path.join(root, sub.snapshot_path), stored_name) if root else None
    if not path:
        raise HTTPException(status_code=404)
    return FileResponse(path, filename=stored_name, headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


@app.get("/teacher/assignments", response_class=HTMLResponse)
def teacher_assignments(request: Request, user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user): return RedirectResponse("/", status_code=303)
    students = list(db.scalars(select(models.User).where(models.User.role.in_(("student", "worker")), models.User.active.is_(True)).order_by(models.User.username)))
    listing = select(models.HomeworkAssignment)
    if user.role == "teacher":
        # a teacher only sees the assignments they created; admin sees all
        listing = listing.where(models.HomeworkAssignment.created_by == user.id)
    assignments = list(db.scalars(listing.order_by(models.HomeworkAssignment.created_at.desc())))
    rows=[]
    for a in assignments:
        student=db.get(models.User,a.student_id)
        count=db.scalar(select(func.count()).select_from(models.AssignmentSubmission).where(models.AssignmentSubmission.assignment_id==a.id)) or 0
        rows.append({"assignment":a,"student":student.display_name or student.username if student else "(deleted)","submissions":count})
    courses=[c for c in load_courses() if c.get("day")]
    flash = f"已布置 {request.query_params['created']} 个任务" if request.query_params.get("created","").isdigit() else ""
    return render(request,"teacher_assignments.html",user=user,students=students,assignments=rows,
                  courses=courses,flash=flash)


@app.post("/teacher/assignments")
def create_assignment(request: Request, student_ids: str = Form(""), title: str = Form(""),
                      description: str = Form(""), release_ids: str = Form(""), mode: str = Form("homework"),
                      due_local: str = Form(""), csrf: str = Form(""), user=Depends(current_user),
                      db: Session=Depends(get_db)):
    if not _require_teacher(user): raise HTTPException(status_code=403)
    check_csrf(request,csrf)
    ids=[]
    for raw in student_ids.replace(";", ",").split(","):
        raw=raw.strip()
        if raw.isdigit(): ids.append(int(raw))
    ids=list(dict.fromkeys(ids))
    if not ids: raise HTTPException(status_code=400,detail="请至少选择一名学生")
    if len(ids)>60: raise HTTPException(status_code=400,detail="一次最多布置60名学生")
    students=[]
    for sid in ids:
        student=db.get(models.User,sid)
        if not student or not student.active or student.role not in ("student", "worker"):
            raise HTTPException(status_code=404,detail=f"学生账号无效：{sid}")
        students.append(student)
    if mode not in ("homework","practice_exam"): raise HTTPException(status_code=400)
    rids=list(dict.fromkeys(x.strip() for x in release_ids.split(",") if x.strip()))
    if not rids: raise HTTPException(status_code=400,detail="至少选择一个已发布课程")
    snapshot=_assignment_snapshot(rids)
    if mode=="practice_exam" and len(rids)<3:
        raise HTTPException(status_code=400,detail="练习模拟考试需包含模块一、模块二、模块三至少三个模块的课程")
    due_at=None
    if mode=="practice_exam" and due_local.strip():
        # the 180-minute simulation is timed from the moment the student presses start
        raise HTTPException(status_code=400,detail="练习模拟考试不需要固定截止时间，使用开始后的180分钟")
    if due_local.strip():
        try:
            due_at=timeutil.from_local(due_local)
        except ValueError as exc:
            raise HTTPException(status_code=400,detail=str(exc)) from exc
        if due_at<=datetime.now(timezone.utc):
            raise HTTPException(status_code=400,detail="截止时间已过，请选择以后的时间")
    now=datetime.now(timezone.utc)
    created=0
    for student in students:
        assignment=models.HomeworkAssignment(id=uuid.uuid4().hex,student_id=student.id,created_by=user.id,
            title=title.strip()[:160] or ("180分钟练习模拟考试" if mode=="practice_exam" else "课程作业"),
            description=description[:5000],release_ids=json.dumps(rids),
            resource_snapshot=json.dumps(snapshot,ensure_ascii=False),
            mode=mode,version="v1",duration_minutes=180 if mode=="practice_exam" else 0,due_at=due_at)
        db.add(assignment);created+=1
        audit(db,user.username,"assignment_create",student.username,
              f"{assignment.id};{mode};{','.join(rids)};due={due_at.isoformat() if due_at else '-'}")
    db.commit()
    return RedirectResponse(f"/teacher/assignments?created={created}",status_code=303)


@app.get("/teacher/assignments/{assignment_id}", response_class=HTMLResponse)
def teacher_assignment_detail(assignment_id: str, request: Request, user=Depends(current_user), db: Session=Depends(get_db)):
    if not _require_teacher(user): return RedirectResponse("/",status_code=303)
    assignment=db.get(models.HomeworkAssignment,assignment_id)
    if assignment is None or (user.role=="teacher" and assignment.created_by!=user.id): raise HTTPException(status_code=404)
    subs=list(db.scalars(select(models.AssignmentSubmission).where(models.AssignmentSubmission.assignment_id==assignment_id)
                         .order_by(models.AssignmentSubmission.submitted_at.desc())))
    root=os.environ.get("ASSIGNMENT_FILES_DIR",""); items=[]
    for s in subs:
        files=json.loads(s.metadata_json); grades=list(db.scalars(select(models.AssignmentGrade).where(models.AssignmentGrade.submission_id==s.id).order_by(models.AssignmentGrade.graded_at.desc())))
        items.append({"submission":s,"files":files,"grade":grades[0] if grades else None})
    return render(request,"teacher_assignment_detail.html",user=user,assignment=assignment,items=items)


@app.get("/teacher/assignments/{assignment_id}/files/{submission_id}/{stored_name}")
def teacher_download_submission(assignment_id: str, submission_id: str, stored_name: str,
                               request: Request, user=Depends(current_user), db: Session=Depends(get_db)):
    if not _require_teacher(user): raise HTTPException(status_code=403)
    assignment=db.get(models.HomeworkAssignment,assignment_id); sub=db.get(models.AssignmentSubmission,submission_id)
    if not assignment or (user.role=="teacher" and assignment.created_by!=user.id) or not sub or sub.assignment_id!=assignment_id: raise HTTPException(status_code=404)
    root=os.environ.get("ASSIGNMENT_FILES_DIR","")
    from .services import submissions as submission_store
    path=submission_store.safe_file(os.path.join(root,sub.snapshot_path),stored_name) if root else None
    if not path: raise HTTPException(status_code=404)
    return FileResponse(path,filename=stored_name,headers={"Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff"})


@app.post("/teacher/assignments/{assignment_id}/grade")
def grade_submission(assignment_id: str, request: Request, submission_id: str = Form(...),
                     score: float = Form(...), comments: str = Form(""), csrf: str = Form(""),
                     user=Depends(current_user), db: Session=Depends(get_db)):
    if not _require_teacher(user): raise HTTPException(status_code=403)
    check_csrf(request,csrf)
    if score<0 or score>100: raise HTTPException(status_code=400,detail="分数须在0到100之间")
    assignment=db.get(models.HomeworkAssignment,assignment_id); sub=db.get(models.AssignmentSubmission,submission_id)
    if not assignment or (user.role=="teacher" and assignment.created_by!=user.id) or not sub or sub.assignment_id!=assignment_id: raise HTTPException(status_code=404)
    db.add(models.AssignmentGrade(submission_id=submission_id,graded_by=user.id,score=score,comments=comments[:5000]))
    audit(db,user.username,"assignment_grade",submission_id,f"score={score}")
    db.commit()
    return RedirectResponse(f"/teacher/assignments/{assignment_id}",status_code=303)


@app.get("/teacher/assignment-grades.csv")
def export_assignment_grades(request: Request, user=Depends(current_user), db: Session=Depends(get_db)):
    if not _require_teacher(user): raise HTTPException(status_code=403)
    writer_io=io.StringIO();writer=csv.writer(writer_io)
    writer.writerow(["任务","类型","学生账号","截止（北京时间）","提交版本","提交时间（北京时间）","分数","评语"])
    statement=select(models.HomeworkAssignment,models.AssignmentSubmission,models.User,models.AssignmentGrade).join(
        models.AssignmentSubmission,models.AssignmentSubmission.assignment_id==models.HomeworkAssignment.id).join(
        models.User,models.User.id==models.AssignmentSubmission.student_id).outerjoin(
        models.AssignmentGrade,models.AssignmentGrade.submission_id==models.AssignmentSubmission.id)
    if user.role=="teacher": statement=statement.where(models.HomeworkAssignment.created_by==user.id)
    for a,s,student,grade in db.execute(statement.order_by(models.AssignmentSubmission.submitted_at)):
        vals=[a.title,"180分钟练习模拟" if a.mode=="practice_exam" else "作业",student.username,
              timeutil.to_local(a.due_at) if a.due_at else ("开始后180分钟" if a.mode=="practice_exam" else ""),
              s.version_no,timeutil.to_local(s.submitted_at),grade.score if grade else "",grade.comments if grade else ""]
        writer.writerow([_clean_csv(x) for x in vals])
    return Response("\\ufeff"+writer_io.getvalue(),media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition":"attachment; filename=assignment-grades.csv","Cache-Control":"private, no-store"})


@app.get("/teacher/resources", response_class=HTMLResponse)
def teacher_resource_status(request: Request, user=Depends(current_user)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    path = os.environ.get("RESOURCE_STATUS_FILE", "")
    data, error = {}, ""
    try:
        if not path or not os.path.isfile(path):
            error = "Hub 尚未写入资源快照（学生下一次启动环境时更新）。"
        else:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            if time.time() - float(data.get("observed_at", 0)) > 600:
                error = "资源快照超过10分钟，属于过期数据；请勿据此判断当前准入。"
    except Exception as exc:  # noqa: BLE001
        error = f"资源快照读取失败：{type(exc).__name__}"
    return render(request, "teacher_resources.html", user=user, data=data, error=error)


@app.get("/teacher/practice", response_class=HTMLResponse)
def teacher_practice(request: Request, user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    A, U, R = models.PracticeAction, models.User, models.ReviewState
    # First and latest are determined by monotonic event ID, not an unordered table scan.
    first = (select(A.user_id.label("user_id"), A.qid.label("qid"), func.min(A.id).label("id"))
             .where(A.action == "submit").group_by(A.user_id, A.qid).subquery())
    latest = (select(A.user_id.label("user_id"), A.qid.label("qid"), func.max(A.id).label("id"))
              .where(A.action == "submit").group_by(A.user_id, A.qid).subquery())
    counts = (select(A.user_id.label("uid"), func.count().label("submissions"),
                     func.count(func.distinct(A.qid)).label("attempted"), func.max(A.created_at).label("last"))
              .where(A.action == "submit").group_by(A.user_id).subquery())
    first_stats = (select(A.user_id.label("uid"),
                          func.sum(case((A.correct.is_(True), 1), else_=0)).label("first_correct"))
                   .join(first, A.id == first.c.id).group_by(A.user_id).subquery())
    final_stats = (select(A.user_id.label("uid"),
                          func.sum(case((A.correct.is_(True), 1), else_=0)).label("final_correct"))
                   .join(latest, A.id == latest.c.id).group_by(A.user_id).subquery())
    independent = (select(A.user_id.label("uid"), func.count(func.distinct(A.qid)).label("independent_correct"))
                   .where(A.action == "submit", A.independent.is_(True)).group_by(A.user_id).subquery())
    hints = (select(A.user_id.label("uid"), func.count().label("hints"))
             .where(A.action.in_(("hint1", "hint2", "hint3", "answer")))
             .group_by(A.user_id).subquery())
    due = (select(R.user_id.label("uid"), func.count().label("due"))
           .where(R.state != "mastered", R.due_at <= datetime.now(timezone.utc))
           .group_by(R.user_id).subquery())
    statement = (select(U.username, U.display_name, counts.c.submissions, counts.c.attempted, counts.c.last,
                        first_stats.c.first_correct, final_stats.c.final_correct,
                        independent.c.independent_correct, hints.c.hints, due.c.due)
                 .outerjoin(counts, counts.c.uid == U.id).outerjoin(first_stats, first_stats.c.uid == U.id)
                 .outerjoin(final_stats, final_stats.c.uid == U.id).outerjoin(independent, independent.c.uid == U.id)
                 .outerjoin(hints, hints.c.uid == U.id).outerjoin(due, due.c.uid == U.id)
                 .where(U.active.is_(True), U.role.in_(("student", "worker"))).order_by(U.username))
    rows = [dict(r._mapping) for r in db.execute(statement)]
    hard = db.execute(select(A.qid, models.Question.topic, func.count().label("count"))
                      .join(models.Question, models.Question.qid == A.qid)
                      .join(U, U.id == A.user_id)
                      .where(A.action == "submit", A.correct.is_(False), U.active.is_(True), U.role.in_(("student", "worker")))
                      .group_by(A.qid, models.Question.topic).order_by(func.count().desc(), A.qid).limit(10))
    hard_rows = [dict(r._mapping) for r in hard]
    total_q = db.scalar(select(func.count()).select_from(models.Question)) or 0
    return render(request, "teacher_practice.html", user=user, rows=rows, hard=hard_rows, total_q=total_q)


def _require_teacher(user):
    return user is not None and user.role in ("teacher", "admin")


def can_manage(actor, target_role: str) -> bool:
    """Admin manages every account. A teacher manages students only."""
    if actor.role == "admin":
        return True
    return actor.role == "teacher" and target_role in ("student", "worker")


def can_assign(actor, role: str) -> bool:
    """Admin may create/assign any role. A teacher may create students only."""
    if actor.role == "admin":
        return role in ROLES
    return actor.role == "teacher" and role in ("student", "worker")


def _admin_count(db) -> int:
    return len(db.scalars(select(models.User).where(models.User.role == "admin",
                                                    models.User.active.is_(True))).all())


@app.get("/teacher/", response_class=HTMLResponse)
def teacher_home(request: Request, user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    return render(request, "teacher_users.html", user=user, users=_all_users(db), roles=ROLES,
                  notice=request.query_params.get("msg"), error=None, new_account=None,
                  can_manage=can_manage, can_assign=can_assign, role_label=ROLE_LABEL)


def _all_users(db):
    return db.scalars(select(models.User).order_by(models.User.role, models.User.username)).all()


def _page(request, user, db, *, error=None, notice=None, new_account=None, status=200):
    return render(request, "teacher_users.html", user=user, users=_all_users(db), roles=ROLES,
                  notice=notice, error=error, new_account=new_account, status=status,
                  can_manage=can_manage, can_assign=can_assign, role_label=ROLE_LABEL)


def _chosen_password(password: str):
    """Returns (password, generated?) or raises ValueError with a Chinese message."""
    if not password:
        return generate_password(), True
    err = validate_new_password(password)
    if err:
        raise ValueError(err)
    return password, False


@app.post("/teacher/users", response_class=HTMLResponse)
def teacher_create_user(request: Request, username: str = Form(""), display_name: str = Form(""),
                        role: str = Form("student"), gpu: str = Form(""), password: str = Form(""),
                        force_change: str = Form(""), csrf: str = Form(""),
                        user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    uname = username.strip().lower()
    if not valid_username(uname):
        return _page(request, user, db, error="账号只能是3~32位小写字母、数字或下划线", status=400)
    if role not in ROLES or not can_assign(user, role):
        return _page(request, user, db, error="角色无效或权限不足", status=403)
    if db.scalar(select(models.User).where(models.User.username == uname)):
        return _page(request, user, db, error=f"账号 {uname} 已存在", status=400)
    try:
        pwd, generated = _chosen_password(password)
    except ValueError as e:
        return _page(request, user, db, error=str(e), status=400)
    db.add(models.User(username=uname, display_name=display_name.strip()[:64],
                       password_hash=hash_password(pwd), role=role,
                       must_change_password=bool(force_change) or generated,
                       gpu_allowed=bool(gpu)))
    audit(db, user.username, "user_create", uname,
          f"role={role} gpu={bool(gpu)} generated_pw={generated}")
    db.commit()
    return _page(request, user, db, notice=f"已创建{ROLE_LABEL[role]}账号 {uname}",
                 new_account=(uname, pwd) if generated else None)


@app.post("/teacher/users/{username}/reset", response_class=HTMLResponse)
def teacher_reset_password(username: str, request: Request, password: str = Form(""),
                           csrf: str = Form(""), user=Depends(current_user),
                           db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    target = db.scalar(select(models.User).where(models.User.username == username))
    if target is None:
        return _page(request, user, db, error="账号不存在", status=404)
    if not can_manage(user, target.role):
        return _page(request, user, db, error="权限不足：不能管理该账号", status=403)
    try:
        pwd, generated = _chosen_password(password)
    except ValueError as e:
        return _page(request, user, db, error=str(e), status=400)
    target.password_hash = hash_password(pwd)
    target.must_change_password = True
    rotate_nonce(target)          # any old session of this student stops working
    audit(db, user.username, "password_reset", username, f"generated={generated}")
    db.commit()
    return _page(request, user, db, notice=f"已重置 {username} 的密码",
                 new_account=(username, pwd) if generated else None)


@app.post("/teacher/users/{username}/permissions", response_class=HTMLResponse)
def teacher_set_permissions(username: str, request: Request, role: str = Form(""),
                            gpu: str = Form(""), active: str = Form(""), csrf: str = Form(""),
                            user=Depends(current_user), db: Session = Depends(get_db)):
    """Set role, GPU permission and enabled state of one account."""
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    target = db.scalar(select(models.User).where(models.User.username == username))
    if target is None:
        return _page(request, user, db, error="账号不存在", status=404)
    if target.id == user.id and (role != target.role or not active):
        return _page(request, user, db, error="不能修改自己的角色或禁用自己", status=400)
    if not can_manage(user, target.role):
        return _page(request, user, db, error="权限不足：不能管理该账号", status=403)
    if role not in ROLES or not can_assign(user, role):
        return _page(request, user, db, error="角色无效或权限不足", status=403)
    new_active = bool(active)
    if target.role == "admin" and (role != "admin" or not new_active) and _admin_count(db) <= 1:
        return _page(request, user, db, error="至少需要保留一个启用中的管理员账号", status=400)
    changes = []
    if target.role != role:
        changes.append(f"role {target.role}->{role}")
        target.role = role
    if target.gpu_allowed != bool(gpu):
        changes.append(f"gpu->{bool(gpu)}")
        target.gpu_allowed = bool(gpu)
    if target.active != new_active:
        changes.append(f"active->{new_active}")
        target.active = new_active
    if changes:
        rotate_nonce(target)      # role/GPU/disable changes take effect for live sessions too
        audit(db, user.username, "permissions_set", username, "; ".join(changes))
        db.commit()
    return _page(request, user, db, notice=f"已保存 {username} 的权限")


@app.post("/teacher/users/{username}/delete", response_class=HTMLResponse)
def teacher_delete_user(username: str, request: Request, csrf: str = Form(""),
                        user=Depends(current_user), db: Session = Depends(get_db)):
    """Permanently delete an account. Student work folders on disk are NOT removed."""
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    target = db.scalar(select(models.User).where(models.User.username == username))
    if target is None:
        return _page(request, user, db, error="账号不存在", status=404)
    if target.id == user.id:
        return _page(request, user, db, error="不能删除当前登录的账号", status=400)
    if not can_manage(user, target.role):
        return _page(request, user, db, error="权限不足：不能删除该账号", status=403)
    if target.role == "admin" and target.active and _admin_count(db) <= 1:
        return _page(request, user, db, error="至少需要保留一个启用中的管理员账号", status=400)
    audit(db, user.username, "user_delete", username, f"role={target.role}")
    db.delete(target)
    db.commit()
    return _page(request, user, db, notice=f"已删除账号 {username}（学生工作目录已保留）")


@app.post("/teacher/users/{username}/gpu")
def teacher_toggle_gpu(username: str, request: Request, csrf: str = Form(""),
                       user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    target = db.scalar(select(models.User).where(models.User.username == username))
    if target and target.role in ("student", "worker") and can_manage(user, target.role):
        target.gpu_allowed = not target.gpu_allowed
        rotate_nonce(target)      # GPU permission is re-checked at the next Hub request
        audit(db, user.username, "gpu_grant" if target.gpu_allowed else "gpu_revoke", username)
        db.commit()
    return RedirectResponse("/teacher/", status_code=303)


@app.post("/teacher/users/{username}/toggle")
def teacher_toggle_user(username: str, request: Request, csrf: str = Form(""),
                        user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    target = db.scalar(select(models.User).where(models.User.username == username))
    if target and target.id != user.id and can_manage(user, target.role):
        if target.active and target.role == "admin" and _admin_count(db) <= 1:
            return RedirectResponse("/teacher/", status_code=303)
        target.active = not target.active
        rotate_nonce(target)
        audit(db, user.username, "user_enable" if target.active else "user_disable", username)
        db.commit()
    return RedirectResponse("/teacher/", status_code=303)


@app.get("/internal/whoami")
def internal_whoami(request: Request, db: Session = Depends(get_db)):
    """Called by nginx (auth_request) before every /hub/ request. Only the portal session cookie
    is checked. nginx hides /internal/ from clients, so only the gateway can reach this."""
    uid = request.session.get("uid")
    user = db.get(models.User, uid) if uid else None
    if user is None or not user.active or user.session_nonce != request.session.get("nonce"):
        return Response(status_code=401)
    if user.must_change_password:
        # a student who has not set their own password yet may not enter the lab environment.
        # X-Auth-Reason lets nginx send that student to /password instead of to the login page.
        return Response(status_code=401, headers={"X-Portal-Reason": "password",
                                                  "X-Auth-Reason": "PASSWORD_GATE"})
    return Response(status_code=204, headers={
        "X-Portal-User": user.username,
        "X-Portal-Role": user.role,
        "X-Portal-GPU": "1" if user.gpu_allowed else "0",
    })


@app.get("/internal/notebook-auth")
def internal_notebook_auth(request: Request, db: Session = Depends(get_db)):
    """Authorise /user/ and /hub/api/ for browsers (portal session) and for external IDE clients
    (a JupyterHub token created on /hub/token). The token is validated by the hub using that very
    token, so the hub keeps deciding scopes and RBAC; this endpoint only refuses accounts the
    portal knows are disabled or still password-gated, and requests aimed at another student's
    server. No admin token substitution, and no anonymous fall-back when the hub is unreachable."""
    path = request.headers.get("x-original-path", "") or request.headers.get("x-original-uri", "/")
    path = path.split("?", 1)[0] or "/"
    method = (request.headers.get("x-original-method") or "GET").upper()
    source, token = ide_auth.client_token_source(request.headers)
    if token and source == "query":
        # JupyterHub 6 refuses URL tokens anyway, and a token in the URL is what proxy logs tend
        # to remember: refuse it here with a clear reason instead of letting it travel.
        return Response(status_code=401, headers={"X-Auth-Reason": "URL_TOKEN_DENIED"})
    if token:
        def lookup(name):
            return db.scalar(select(models.User).where(models.User.username == name))
        status, reason, name = decide_token(path, method, token, HUB_API_URL, lookup, IDE_ENABLED)
        if status != 200:
            who = (name or "token:invalid")[:32]
            key = (who, reason)
            now = time.monotonic()
            if _audit_seen.get(key, 0) < now - 60:      # a reconnecting IDE must not flood audits
                _audit_seen[key] = now
                audit(db, who, "ide_denied", reason,
                      f"{method} {request.headers.get('x-original-uri', path)[:180]}")
                try:
                    db.commit()
                except Exception:  # noqa: BLE001: auditing must never decide the request
                    db.rollback()
            return Response(status_code=status, headers={"X-Auth-Reason": reason})
        user = lookup(name)
        return Response(status_code=204, headers={
            "X-Portal-User": name,
            "X-Portal-Role": user.role if user else "student",
            "X-Portal-GPU": "1" if (user and user.gpu_allowed) else "0",
        })

    uid = request.session.get("uid")
    user = db.get(models.User, uid) if uid else None
    if user is None or not user.active or user.session_nonce != request.session.get("nonce"):
        return Response(status_code=401, headers={"X-Auth-Reason": "SESSION"})
    if user.must_change_password:
        return Response(status_code=401, headers={"X-Auth-Reason": "PASSWORD_GATE"})
    if not path.startswith("/hub/api"):        # a browser may use every hub API endpoint
        match = USER_PATH.match(path)
        if match is not None and match.group("user") != user.username:
            # student A must not read student B's server; anything else the hub answers itself
            audit(db, user.username, "notebook_denied", match.group("user"),
                  f"{method} {request.headers.get('x-original-uri', path)[:180]}")
            try:
                db.commit()
            except Exception:  # noqa: BLE001
                db.rollback()
            return Response(status_code=403, headers={"X-Auth-Reason": "CROSS_USER"})
    return Response(status_code=204, headers={
        "X-Portal-User": user.username,
        "X-Portal-Role": user.role,
        "X-Portal-GPU": "1" if user.gpu_allowed else "0",
    })


USER_PATH = ide_auth.USER_PATH
TOKEN_RE = ide_auth.TOKEN_RE                        # printable, bounded, no spaces
HubUnavailable = ide_auth.HubUnavailable


def decide_token(path, method, token, hub_api, users, ide_enabled):
    """users: callable username -> portal user row. Returns (status, reason, username)."""
    return ide_auth.decide(path, method, token, hub_api, users, ide_enabled)


def safe_next(value: str) -> str:
    """Only allow local paths (prevents open redirects)."""
    if not value or not value.startswith("/") or value.startswith("//") or "\\" in value:
        return "/"
    return value


def _hub_self(cookie_header: str):
    """Ask the hub, using the browser's own hub cookie, what its current login looks like. Only
    used to show the run state on the connect page; a failure simply means 'not started yet'."""
    if not cookie_header:
        return None
    try:
        request = urllib.request.Request(HUB_API_URL + "/user", headers={"Cookie": cookie_header})
        with urllib.request.urlopen(request, timeout=4) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception:  # noqa: BLE001: a status probe must never break the page
        return None
    return data if isinstance(data, dict) and data.get("kind") == "user" else None


@app.post("/internal/verify")
async def internal_verify(request: Request):
    """Called only by the JupyterHub authenticator on the internal Docker network.
    Nginx does not expose /internal/ to clients."""
    if not INTERNAL_TOKEN or request.headers.get("X-Internal-Token") != INTERNAL_TOKEN:
        return JSONResponse({"ok": False, "error": "forbidden"}, status_code=403)
    body = await request.json()
    uname = str(body.get("username", "")).strip().lower()
    pwd = str(body.get("password", ""))
    db = SessionLocal()
    try:
        user = db.scalar(select(models.User).where(models.User.username == uname))
        ok = bool(user and user.active and verify_password(pwd, user.password_hash))
        if ok is False and user is not None:
            audit(db, uname, "hub_login_fail")
            db.commit()
        return {"ok": ok, "role": user.role if ok else None,
                "gpu_allowed": bool(user.gpu_allowed) if ok else False}
    finally:
        db.close()


# V0.5 browser-local lesson routes are registered after auth/render dependencies exist.
from .routers.visual_lab import create_router as _create_visual_lab_router
app.include_router(_create_visual_lab_router(current_user, render))
from .routers.material_library import create_router as _create_material_library_router
app.include_router(_create_material_library_router(current_user, render, Path(CURRICULUM_MANIFEST).parent))
from .routers.mastery import create_router as _create_mastery_router
app.include_router(_create_mastery_router(current_user, render, SessionLocal,
                                           Path(CURRICULUM_MANIFEST).parent / "knowledge/registry.json"))
from .routers.practice_packages import create_router as _create_practice_packages_router
try:
    from shared import practice_packages as _package_store  # repository execution
except ModuleNotFoundError:
    sys.path.insert(0, str(BASE.parent / 'shared'))
    import practice_packages as _package_store  # Compose mount
app.include_router(_create_practice_packages_router(current_user, render, check_csrf, _package_store))
from .routers.notebook_progress import create_router as _create_notebook_progress_router
app.include_router(_create_notebook_progress_router(current_user, render, SessionLocal, check_csrf,
                                                     Path(CURRICULUM_MANIFEST).parent))
