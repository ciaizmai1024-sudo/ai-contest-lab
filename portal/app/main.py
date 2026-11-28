import os
import secrets
from pathlib import Path

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from . import models  # noqa: F401  (register tables)
from .db import Base, SessionLocal, engine
from .rate_limit import limiter
from .security import (ROLES, generate_password, hash_password, valid_username,
                       validate_new_password, verify_password)

BASE = Path(__file__).parent
templates = Jinja2Templates(directory=str(BASE / "templates"))
INTERNAL_TOKEN = os.environ.get("INTERNAL_TOKEN", "")
SECRET_KEY = os.environ["PORTAL_SECRET_KEY"]

app = FastAPI(title="AI Contest Lab 门户", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="lax",
                   https_only=os.environ.get("COOKIE_SECURE", "0") == "1", max_age=8 * 3600)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    resp.headers["Referrer-Policy"] = "same-origin"
    return resp


@app.on_event("startup")
def _init_db() -> None:
    Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def audit(db: Session, actor: str, action: str, target: str = "", detail: str = "") -> None:
    db.add(models.AuditLog(actor=actor, action=action, target=target, detail=detail))


def current_user(request: Request, db: Session = Depends(get_db)):
    uid = request.session.get("uid")
    if not uid:
        return None
    user = db.get(models.User, uid)
    if user is None or not user.active:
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
    audit(db, uname, "login_ok", detail=client)
    db.commit()
    if user.must_change_password:
        return RedirectResponse("/password", status_code=303)
    return RedirectResponse(safe_next(next), status_code=303)


@app.post("/logout")
def logout(request: Request, csrf: str = Form("")):
    try:
        check_csrf(request, csrf)
    except PermissionError:
        return RedirectResponse("/", status_code=303)
    request.session.clear()
    return RedirectResponse("/", status_code=303)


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
    audit(db, user.username, "password_change", user.username)
    db.commit()
    return render(request, "password.html", user=user, error=None, ok="密码已修改")


@app.get("/student/", response_class=HTMLResponse)
def student_home(request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    return render(request, "student_home.html", user=user)


def _require_teacher(user):
    if user is None or user.role not in ("teacher", "admin"):
        return False
    return True


@app.get("/teacher/", response_class=HTMLResponse)
def teacher_home(request: Request, user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    students = db.scalars(select(models.User).order_by(models.User.username)).all()
    return render(request, "teacher_users.html", user=user, users=students, roles=ROLES,
                  notice=request.query_params.get("msg"), error=None)


@app.post("/teacher/users", response_class=HTMLResponse)
def teacher_create_user(request: Request, username: str = Form(""), display_name: str = Form(""),
                        role: str = Form("student"), gpu: str = Form(""), csrf: str = Form(""),
                        user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    uname = username.strip().lower()
    if not valid_username(uname):
        return _teacher_error(request, user, db, "账号只能是3~32位小写字母、数字或下划线")
    if role not in ROLES or (role == "admin" and user.role != "admin"):
        return _teacher_error(request, user, db, "角色无效或权限不足")
    if db.scalar(select(models.User).where(models.User.username == uname)):
        return _teacher_error(request, user, db, f"账号 {uname} 已存在")
    pwd = generate_password()
    db.add(models.User(username=uname, display_name=display_name.strip()[:64],
                       password_hash=hash_password(pwd), role=role, must_change_password=True,
                       gpu_allowed=bool(gpu)))
    audit(db, user.username, "user_create", uname, f"role={role} gpu={bool(gpu)}")
    db.commit()
    return render(request, "teacher_users.html", user=user, users=_all_users(db), roles=ROLES,
                  notice=None, error=None, new_account=(uname, pwd))


def _all_users(db):
    return db.scalars(select(models.User).order_by(models.User.username)).all()


def _teacher_error(request, user, db, msg):
    return render(request, "teacher_users.html", user=user, users=_all_users(db), roles=ROLES,
                  notice=None, error=msg, new_account=None, status=400)


@app.post("/teacher/users/{username}/reset", response_class=HTMLResponse)
def teacher_reset_password(username: str, request: Request, csrf: str = Form(""),
                           user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    target = db.scalar(select(models.User).where(models.User.username == username))
    if target is None:
        return _teacher_error(request, user, db, "账号不存在")
    if target.role == "admin" and user.role != "admin":
        return _teacher_error(request, user, db, "权限不足")
    pwd = generate_password()
    target.password_hash = hash_password(pwd)
    target.must_change_password = True
    audit(db, user.username, "password_reset", username)
    db.commit()
    return render(request, "teacher_users.html", user=user, users=_all_users(db), roles=ROLES,
                  notice=None, error=None, new_account=(username, pwd))


@app.post("/teacher/users/{username}/gpu")
def teacher_toggle_gpu(username: str, request: Request, csrf: str = Form(""),
                       user=Depends(current_user), db: Session = Depends(get_db)):
    if not _require_teacher(user):
        return RedirectResponse("/", status_code=303)
    check_csrf(request, csrf)
    target = db.scalar(select(models.User).where(models.User.username == username))
    if target and target.role == "student":
        target.gpu_allowed = not target.gpu_allowed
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
    if target and target.id != user.id:
        target.active = not target.active
        audit(db, user.username, "user_enable" if target.active else "user_disable", username)
        db.commit()
    return RedirectResponse("/teacher/", status_code=303)


@app.get("/internal/whoami")
def internal_whoami(request: Request, db: Session = Depends(get_db)):
    """Called by nginx (auth_request) before every /hub/ request. Only the portal session cookie
    is checked. nginx hides /internal/ from clients, so only the gateway can reach this."""
    uid = request.session.get("uid")
    user = db.get(models.User, uid) if uid else None
    if user is None or not user.active:
        return Response(status_code=401)
    return Response(status_code=204, headers={
        "X-Portal-User": user.username,
        "X-Portal-Role": user.role,
        "X-Portal-GPU": "1" if user.gpu_allowed else "0",
    })


def safe_next(value: str) -> str:
    """Only allow local paths (prevents open redirects)."""
    if not value or not value.startswith("/") or value.startswith("//") or "\\" in value:
        return "/"
    return value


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
