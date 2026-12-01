import re
import secrets

import bcrypt

USERNAME_RE = re.compile(r"^[a-z0-9_]{3,32}$")
ROLES = ("student", "worker", "teacher", "admin")
LEARNER_ROLES = ("student", "worker")
_ALPHABET = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789"


def hash_password(password: str) -> str:
    raw = password.encode("utf-8")
    if len(raw) > 72:
        raise ValueError("密码不能超过72字节")
    return bcrypt.hashpw(raw, bcrypt.gensalt(rounds=12)).decode()


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode())
    except ValueError:
        return False


def validate_new_password(password: str) -> str | None:
    if len(password) < 8:
        return "密码至少8位"
    if len(password.encode("utf-8")) > 72:
        return "密码不能超过72字节"
    return None


def generate_password(length: int = 12) -> str:
    return "".join(secrets.choice(_ALPHABET) for _ in range(length))


def valid_username(username: str) -> bool:
    return bool(USERNAME_RE.match(username))
