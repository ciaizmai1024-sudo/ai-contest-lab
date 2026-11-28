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
    b = sub.add_parser("set-password", help="operator reset (audited); password from stdin/file")
    b.add_argument("--username", required=True)
    b.add_argument("--password-file", default="-")
    args = p.parse_args(argv)

    Base.metadata.create_all(engine)
    uname = args.username.strip().lower()
    if not valid_username(uname):
        print("账号格式无效", file=sys.stderr)
        return 2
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
                           password_hash=hash_password(pwd), must_change_password=False))
        db.add(models.AuditLog(actor="cli", action="user_create", target=uname, detail=f"role={args.role}"))
        db.commit()
    print(f"已创建 {args.role} 账号 {uname}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
