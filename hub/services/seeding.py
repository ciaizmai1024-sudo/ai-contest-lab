"""Deliver training releases into students' work folders.

Rules (same for the spawn hook, the login hook and the backfill command):
- a release is copied from the image folder into work/<destination>;
- only MISSING files are copied, existing student files are never overwritten;
- a marker file per release prevents repeated delivery after the student deletes files;
- every created path is owned by the notebook user (uid/gid 1000).
"""
import os
import re
import shutil
import sys

SEED_MARKER = ".ai_contest_seeded"
USERNAME_RE = re.compile(r"^[a-z0-9_]{3,32}$")
RELEASES = [
    # (release id in curriculum/releases/, destination folder inside work/)
    ("day01-numpy-v1", "模块一专项训练/Day01_NumPy"),
    ("day02-pandas-v1", "模块一专项训练/Day02_Pandas"),
    ("sample-student-m1-v1", "学生组样题/模块一_电信客户流失分析"),
    ("sample-student-m3-v1", "学生组样题/模块三_银行卡号识别"),
]


def _own(path, uid, gid):
    os.chown(path, uid, gid)


def seed_welcome(user_dir, welcome_src, uid, gid):
    marker = os.path.join(user_dir, SEED_MARKER)
    if os.path.exists(marker) or not os.path.isdir(welcome_src):
        return
    for name in os.listdir(welcome_src):
        dst = os.path.join(user_dir, name)
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(welcome_src, name), dst)
            _own(dst, uid, gid)
    with open(marker, "w") as f:
        f.write("seeded\n")
    _own(marker, uid, gid)


def _own_parent_chain(path, stop, uid, gid):
    """Make every directory from path up to (excluding) stop owned by the notebook user."""
    cur = path
    stop = os.path.abspath(stop)
    while os.path.abspath(cur) != stop and os.path.abspath(cur).startswith(stop + os.sep):
        if os.stat(cur).st_uid != uid:
            _own(cur, uid, gid)
        cur = os.path.dirname(cur)


def seed_release(user_dir, release_id, dest_rel, src_root, uid, gid):
    src = os.path.join(src_root, release_id)
    if not os.path.isdir(src):
        return False
    dest = os.path.join(user_dir, dest_rel)
    marker = os.path.join(dest, f".seeded_{release_id}")
    if os.path.exists(marker):
        return False
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        target = os.path.join(dest, rel) if rel != "." else dest
        os.makedirs(target, exist_ok=True)   # os.walk is top-down: parents exist before children
        _own(target, uid, gid)
        for f in files:
            dst = os.path.join(target, f)
            if not os.path.exists(dst):
                shutil.copy2(os.path.join(root, f), dst)
                _own(dst, uid, gid)
    os.makedirs(dest, exist_ok=True)
    _own_parent_chain(dest, user_dir, uid, gid)   # e.g. work/模块一专项训练 must be writable too
    with open(marker, "w") as fh:
        fh.write(release_id + "\n")
    _own(marker, uid, gid)
    return True


def seed_user(user_dir, welcome_src, releases, src_root, uid, gid):
    """Deliver everything that is missing for one student. Returns the list of newly delivered releases."""
    seed_welcome(user_dir, welcome_src, uid, gid)
    delivered = [rid for rid, dest in releases if seed_release(user_dir, rid, dest, src_root, uid, gid)]
    # repair ownership of folders created by earlier deliveries (idempotent)
    for _, dest in releases:
        d = os.path.join(user_dir, dest)
        if os.path.isdir(d):
            _own_parent_chain(d, user_dir, uid, gid)
    return delivered


def backfill(users_root, welcome_src, src_root, uid, gid):
    """Deliver current releases to every existing student folder (never overwrites)."""
    report = {}
    for name in sorted(os.listdir(users_root)):
        path = os.path.join(users_root, name)
        if not USERNAME_RE.match(name) or not os.path.isdir(path):
            continue
        report[name] = seed_user(path, welcome_src, RELEASES, src_root, uid, gid)
    return report


if __name__ == "__main__":
    # docker exec <hub> python -m services.seeding backfill <users_dir>
    if len(sys.argv) != 3 or sys.argv[1] != "backfill":
        raise SystemExit("usage: python -m services.seeding backfill <users_dir>")
    result = backfill(sys.argv[2], os.environ.get("WELCOME_SRC_DIR", "/srv/hub/welcome"),
                      os.environ.get("RELEASES_SRC_DIR", "/srv/hub/releases"),
                      int(os.environ.get("NOTEBOOK_UID", "1000")), int(os.environ.get("NOTEBOOK_GID", "1000")))
    for user, delivered in result.items():
        print(f"{user}: {', '.join(delivered) if delivered else 'up to date'}")
