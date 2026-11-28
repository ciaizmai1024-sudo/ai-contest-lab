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


MODULE1_SCHEDULE = [
    ("Day01", "NumPy 基础", "day01-numpy-v1", True),
    ("Day02", "Pandas 基础", "day02-pandas-v1", True),
    ("Day03", "数据质量分析与缺失值处理", None, False),
    ("Day04", "布尔索引与 IQR 异常值", None, False),
    ("Day05", "特征工程（apply / lambda / map）", None, False),
    ("Day06", "Matplotlib 基础图表", None, False),
    ("Day07", "Seaborn 统计图表", None, False),
    ("Day08", "Scikit-learn：编码、标准化、随机森林", None, False),
    ("Day09", "模块一完整限时模拟", None, False),
]


@app.get("/student/", response_class=HTMLResponse)
def student_home(request: Request, user=Depends(current_user)):
    if user is None:
        return RedirectResponse("/", status_code=303)
    return render(request, "student_home.html", user=user, schedule=MODULE1_SCHEDULE)


ROLE_LABEL = {"student": "学生", "teacher": "教师", "admin": "管理员"}


def _require_teacher(user):
    return user is not None and user.role in ("teacher", "admin")


def can_manage(actor, target_role: str) -> bool:
    """Admin manages every account. A teacher manages students only."""
    if actor.role == "admin":
        return True
    return actor.role == "teacher" and target_role == "student"


def can_assign(actor, role: str) -> bool:
    """Admin may create/assign any role. A teacher may create students only."""
    if actor.role == "admin":
        return role in ROLES
    return actor.role == "teacher" and role == "student"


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
    if target and target.role == "student" and can_manage(user, target.role):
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
    if target and target.id != user.id and can_manage(user, target.role):
        if target.active and target.role == "admin" and _admin_count(db) <= 1:
            return RedirectResponse("/teacher/", status_code=303)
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
