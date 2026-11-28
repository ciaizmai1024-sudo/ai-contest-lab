"""Administrative CLI. Run inside the portal container, e.g.:
  docker compose exec portal python -m app.cli add-user --username t001 --role teacher --password-file /run/secret
Passwords are read from a file or stdin, never from argv (avoid shell history / ps leaks)."""
import argparse
import sys

from sqlalchemy import select

from . import models
from .db import Base, SessionLocal, engine
from .security import ROLES, hash_password, valid_username, validate_new_password


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add-user")
    a.add_argument("--username", required=True)
    a.add_argument("--name", default="")
    a.add_argument("--role", default="student", choices=ROLES)
    a.add_argument("--password-file", default="-", help="'-' reads stdin")
    a.add_argument("--gpu", action="store_true", help="grant GPU notebook permission")
    g = sub.add_parser("set-gpu", help="grant/revoke GPU notebook permission (audited)")
    g.add_argument("--username", required=True)
    g.add_argument("--on", action="store_true")
    g.add_argument("--off", action="store_true")
    d = sub.add_parser("delete-user", help="delete one account (audited); refuses to delete the last admin")
    d.add_argument("--username", required=True)
    b = sub.add_parser("set-password", help="operator reset (audited); password from stdin/file")
    b.add_argument("--username", required=True)
    b.add_argument("--password-file", default="-")
    sub.add_parser("refresh-question-bank", help="import/refresh curriculum question bank without portal restart")
    sub.add_parser("verify-assignments", help="recheck stored homework/exam snapshots against their SHA256 manifest")
    args = p.parse_args(argv)

    Base.metadata.create_all(engine)
    if args.cmd == "verify-assignments":
        import json
        import os
        from .services import submissions as store
        root = os.environ.get("ASSIGNMENT_FILES_DIR", "")
        if not root:
            print("ASSIGNMENT_FILES_DIR 未配置", file=sys.stderr)
            return 2
        bad = 0
        with SessionLocal() as db:
            rows = list(db.scalars(select(models.AssignmentSubmission)))
            for row in rows:
                ok, problems = store.verify_snapshot(
                    os.path.join(root, row.snapshot_path), json.loads(row.metadata_json))
                if not ok:
                    bad += 1
                    print(f"MISMATCH {row.id} v{row.version_no}: {'; '.join(problems)}")
        print(f"{'FAIL' if bad else 'PASS'}: 已校验{len(rows)}个提交快照，异常{bad}个")
        return 1 if bad else 0
    if args.cmd == "refresh-question-bank":
        from .main import import_question_bank
        report = import_question_bank()
        print(report)
        return 0 if report.get("status") == "ok" else 1
    uname = args.username.strip().lower()
    if not valid_username(uname):
        print("账号格式无效", file=sys.stderr)
        return 2
    if args.cmd == "delete-user":
        with SessionLocal() as db:
            user = db.scalar(select(models.User).where(models.User.username == uname))
            if user is None:
                print(f"账号 {uname} 不存在", file=sys.stderr)
                return 1
            if user.role == "admin" and db.scalar(select(models.User.id).where(
                    models.User.role == "admin", models.User.active.is_(True), models.User.id != user.id)) is None:
                print("拒绝删除最后一个启用中的管理员", file=sys.stderr)
                return 1
            db.delete(user)
            db.add(models.AuditLog(actor="cli", action="user_delete", target=uname))
            db.commit()
        print(f"已删除账号 {uname}")
        return 0
    if args.cmd == "set-gpu":
        with SessionLocal() as db:
            user = db.scalar(select(models.User).where(models.User.username == uname))
            if user is None or args.on == args.off:
                print("账号不存在或参数错误（需指定 --on 或 --off）", file=sys.stderr)
                return 1
            user.gpu_allowed = bool(args.on)
            db.add(models.AuditLog(actor="cli", action="gpu_grant" if args.on else "gpu_revoke", target=uname))
            db.commit()
        print(f"{uname} GPU 权限: {'允许' if args.on else '禁止'}")
        return 0
    pwd = (sys.stdin.readline() if args.password_file == "-" else open(args.password_file).readline()).strip("\n")
    err = validate_new_password(pwd)
    if err:
        print(err, file=sys.stderr)
        return 2
    if args.cmd == "set-password":
        with SessionLocal() as db:
            user = db.scalar(select(models.User).where(models.User.username == uname))
            if user is None:
                print(f"账号 {uname} 不存在", file=sys.stderr)
                return 1
            user.password_hash = hash_password(pwd)
            user.must_change_password = False
            db.add(models.AuditLog(actor="cli", action="password_reset", target=uname, detail="operator"))
            db.commit()
        print(f"已重置 {uname} 的密码")
        return 0
    with SessionLocal() as db:
        if db.scalar(select(models.User).where(models.User.username == uname)):
            print(f"账号 {uname} 已存在", file=sys.stderr)
            return 1
        db.add(models.User(username=uname, display_name=args.name, role=args.role,
                           password_hash=hash_password(pwd), must_change_password=False,
                           gpu_allowed=args.gpu))
        db.add(models.AuditLog(actor="cli", action="user_create", target=uname, detail=f"role={args.role}"))
        db.commit()
    print(f"已创建 {args.role} 账号 {uname}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
