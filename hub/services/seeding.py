"""Deliver course releases into student work folders (hub side).

Safety rules, deliberately strict because the target folders are writable by students:
- every operation is relative to a directory descriptor we opened (openat/mkdirat/unlinkat), and
  directories are opened with O_NOFOLLOW, so a symlink planted by a student is never followed;
- files are created with O_EXCL | O_NOFOLLOW: existing files (including symlinks) are kept, never
  overwritten, never written through;
- nothing is deleted except our own lock file and (on explicit reclaim) one marker file;
- ownership is fixed with fchown/fchmod on descriptors we opened, never on a path we resolved;
- a per-user lock file outside the student folders makes concurrent delivery safe and retryable;
- every run is appended to a JSONL delivery log that students cannot see.

Course list comes from curriculum/manifest.json (same file the portal shows).
"""
import contextlib
import errno
import json
import logging
import os
import re
import shutil
import stat
import uuid
import sys
import time

import course_manifest  # shared/course_manifest.py (on PYTHONPATH in the hub image and in tests)

log = logging.getLogger("seeding")

USERNAME_RE = re.compile(r"^[a-z0-9_]{3,32}$")
O_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
LOCK_STALE_SECONDS = 300


class SeedError(RuntimeError):
    pass


@contextlib.contextmanager
def _dir_ctx(path):
    fd = _open_dir(path)
    try:
        yield fd
    finally:
        os.close(fd)


def _open_dir(path, *, nofollow=True):
    """Open a directory without ever following a symlink in the last component."""
    flags = os.O_RDONLY | os.O_DIRECTORY | (O_NOFOLLOW if nofollow else 0)
    try:
        return os.open(path, flags)
    except OSError as exc:
        raise SeedError(f"{path}: cannot open ({errno.errorcode.get(exc.errno, exc.errno)}; "
                        f"symlinks are not followed)") from exc


def _ensure_dir(parent_fd, name, uid, gid):
    """mkdirat + open (no follow). Returns (fd, created). Raises SeedError on a symlink."""
    try:
        os.mkdir(name, 0o755, dir_fd=parent_fd)
        created = True
    except FileExistsError:
        created = False
    try:
        fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | O_NOFOLLOW, dir_fd=parent_fd)
    except OSError as exc:
        raise SeedError(f"{name}: not a real directory ({errno.errorcode.get(exc.errno, exc.errno)})") from exc
    try:
        st = os.fstat(fd)
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
            raise SeedError(f"{name}: not a directory")
        if st.st_uid != uid:
            # a folder created earlier by root: hand it to the student and make it writable
            os.fchown(fd, uid, gid)
            os.fchmod(fd, 0o755)
        # student-owned folders keep their own mode (never silently undo a student chmod)
    except OSError:
        os.close(fd)
        raise
    return fd, created


def _copy_new_file(dir_fd, name, source, uid, gid):
    """Stream into an exclusive temporary file; atomically install without replacing a target."""
    try:
        os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
        return False
    except FileNotFoundError:
        pass
    temp = '.seed-copy-' + uuid.uuid4().hex
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | O_NOFOLLOW, 0o600, dir_fd=dir_fd)
    try:
        with os.fdopen(fd, 'wb') as handle:
            shutil.copyfileobj(source, handle, 1024**2)
            handle.flush()
            os.fchown(handle.fileno(), uid, gid)
            os.fchmod(handle.fileno(), 0o644)
            try:
                os.link(temp, name, src_dir_fd=dir_fd, dst_dir_fd=dir_fd, follow_symlinks=False)
            except FileExistsError:
                return False
        return True
    finally:
        try:
            os.unlink(temp, dir_fd=dir_fd)
        except FileNotFoundError:
            pass


def _write_new_file(dir_fd, name, data, uid, gid):
    """Create a file only if it does not exist. Returns True when written."""
    try:
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | O_NOFOLLOW, 0o600, dir_fd=dir_fd)
    except FileExistsError:
        return False
    try:
        os.write(fd, data)
        os.fchown(fd, uid, gid)
        os.fchmod(fd, 0o644)
    finally:
        os.close(fd)
    return True


class Seeder:
    def __init__(self, *, src_root, welcome_src, manifest, uid, gid, users_root, log_dir=None,
                 lock_dir=None):
        self.src_root, self.welcome_src, self.manifest = src_root, welcome_src, manifest
        self.uid, self.gid, self.users_root = uid, gid, users_root
        self.log_dir = log_dir or os.path.join(os.path.dirname(os.path.abspath(users_root)), ".seed_state")
        self.lock_dir = lock_dir or self.log_dir

    # ---------------- manifest ----------------
    def releases(self, only_published=True):
        entries = course_manifest.load(self.manifest) if only_published else course_manifest.load_all(self.manifest)
        return entries

    # ---------------- locking ----------------
    def _lock(self, username):
        os.makedirs(self.lock_dir, exist_ok=True)
        path = os.path.join(self.lock_dir, f"{username}.seedlock")
        for attempt in (0, 1):
            try:
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | O_NOFOLLOW, 0o600)
                os.write(fd, f"{os.getpid()} {time.time()}\n".encode())
                return fd, path
            except FileExistsError:
                try:
                    if time.time() - os.stat(path).st_mtime > LOCK_STALE_SECONDS:
                        os.unlink(path)          # ours only: lock dir is not student-visible
                        continue
                except OSError:
                    pass
                return None, path
        return None, path

    # ---------------- delivery ----------------
    def seed_user(self, username, *, releases=None, reclaim=None, course_group="student", package_id=None):
        """Add-only delivery scoped to the learner's taskbook group."""
        if not USERNAME_RE.match(username):
            return {"username": username, "status": "rejected", "reason": "bad username"}
        if not os.path.isdir(self.users_root):
            return {"username": username, "status": "rejected", "reason": "no users root"}
        user_dir = os.path.join(self.users_root, username)
        os.makedirs(user_dir, exist_ok=True)
        fd, lock_path = self._lock(username)
        if fd is None:
            return {"username": username, "status": "busy", "reason": "another delivery is running",
                    "releases": []}
        report = {"username": username, "at": int(time.time()), "releases": []}
        try:
            with _dir_ctx(user_dir) as ufd:      # O_NOFOLLOW: a symlinked home is refused
                entries = releases if releases is not None else self.releases()
                if course_group == "worker":
                    entries = [e for e in entries if "worker" in e.get("groups", [])]
                else:
                    entries = [e for e in entries if "worker" not in e.get("groups", [])]
                self._welcome(ufd)
                for entry in entries:
                    report["releases"].append(self._seed_one(ufd, entry, reclaim))
                if (releases is None or package_id) and course_group in ('student', 'worker'):
                    import practice_packages
                    package_root = os.environ.get('PRACTICE_PACKAGES_DIR', '')
                    for pack in practice_packages.packages(package_root):
                        ident = pack['id']
                        if pack['group'] == course_group and (not package_id or package_id == ident):
                            if shutil.disk_usage(self.users_root).free < pack['bytes'] + practice_packages.MIN_FREE:
                                report['releases'].append({'release_id': ident, 'status': 'skipped',
                                                           'reason': 'insufficient free space'})
                                continue
                            with practice_packages.active_payload(package_root, ident) as payload:
                                if payload is None:
                                    continue
                                entry = {'release_id': ident,
                                         'destination': practice_packages.delivery_destination(pack)}
                                report['releases'].append(self._seed_one(
                                    ufd, entry, None, source=payload, named=pack.get('layout') == 'named'))
        except SeedError as exc:
            report["status"] = "error"
            report["reason"] = str(exc)
        finally:
            os.close(fd)
            try:
                os.unlink(lock_path)
            except OSError:
                pass
        report.setdefault("status", "ok")
        self._log(report)
        return report

    def _welcome(self, ufd):
        if not os.path.isdir(self.welcome_src):
            return
        for name in sorted(os.listdir(self.welcome_src)):
            if not name.endswith(".ipynb"):
                continue
            src = os.path.join(self.welcome_src, name)
            try:
                with open(src, "rb") as fh:
                    _write_new_file(ufd, name, fh.read(), self.uid, self.gid)
            except OSError:
                log.warning("welcome %s unreadable", name)

    def _seed_one(self, ufd, entry, reclaim, *, source=None, named=False):
        rid, dest_rel = entry["release_id"], entry["destination"]
        out = {"release_id": rid, "status": "up-to-date", "files": 0}
        src_root_entry = source or os.path.join(self.src_root, rid)
        if not os.path.isdir(src_root_entry):
            out.update(status="skipped", reason="release files missing")
            return out
        if not course_manifest.verify_checksum(entry, self.src_root):
            out.update(status="skipped", reason="checksum mismatch (published files changed)")
            return out
        try:
            opened = []                      # every directory fd we open below (ufd belongs to the caller)

            def descend(base_fd, parts):
                fd = base_fd
                for part in parts:
                    fd, _ = _ensure_dir(fd, part, self.uid, self.gid)
                    if fd != base_fd:
                        opened.append(fd)
                return fd

            marker = f".seeded_{rid}"
            if named:
                try:
                    os.mkdir(dest_rel, 0o700, dir_fd=ufd)
                    created = True
                except FileExistsError:
                    created = False
                dir_fd = os.open(dest_rel, os.O_RDONLY | os.O_DIRECTORY | O_NOFOLLOW, dir_fd=ufd)
                opened.append(dir_fd)
                if created:
                    _write_new_file(dir_fd, marker, (rid + '\n').encode(), self.uid, self.gid)
                    os.fchown(dir_fd, self.uid, self.gid)
                    os.fchmod(dir_fd, 0o755)
                else:
                    try:
                        metadata = os.stat(marker, dir_fd=dir_fd, follow_symlinks=False)
                        if not stat.S_ISREG(metadata.st_mode):
                            raise FileNotFoundError(marker)
                    except FileNotFoundError:
                        raise SeedError('工作目录已有同名文件夹，未覆盖或合并') from None
            else:
                dir_fd = descend(ufd, dest_rel.split("/"))
            if reclaim and rid in reclaim:
                try:
                    # only our own marker, never a student file; the link itself is removed, not its target
                    os.unlink(marker, dir_fd=dir_fd)  # unlink removes the entry itself, never a symlink target
                except OSError:
                    pass
            written = 0
            for dirpath, dirnames, filenames in os.walk(src_root_entry):
                dirnames.sort()
                rel = os.path.relpath(dirpath, src_root_entry)
                target = descend(dir_fd, rel.split(os.sep)) if rel != "." else dir_fd
                for name in sorted(filenames):
                    if name.startswith(".seeded_"):
                        continue
                    with open(os.path.join(dirpath, name), "rb") as fh:
                        if _copy_new_file(target, name, fh, self.uid, self.gid):
                            written += 1
            _write_new_file(dir_fd, marker, (rid + "\n").encode(), self.uid, self.gid)
            out.update(status="delivered" if written else "up-to-date", files=written)
        except SeedError as exc:
            out.update(status="skipped", reason=str(exc))
        except OSError as exc:
            out.update(status="error", reason=f"{errno.errorcode.get(exc.errno, exc.errno)}: {exc}")
        finally:
            # never leak descriptors: the hub runs in a process that also holds the DB and sockets
            for fd in reversed(opened):
                with contextlib.suppress(OSError):
                    os.close(fd)
        return out

    def reclaim(self, username, release_ids):
        by_id = {e["release_id"]: e for e in self.releases()}
        chosen = [by_id[r] for r in release_ids if r in by_id]
        missing = [r for r in release_ids if r not in by_id]
        rep = self.seed_user(username, releases=chosen, reclaim=set(release_ids))
        rep["unknown_releases"] = missing
        return rep

    # ---------------- logging ----------------
    def _log(self, report):
        try:
            os.makedirs(self.log_dir, exist_ok=True)
            path = os.path.join(self.log_dir, "deliveries.jsonl")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | O_NOFOLLOW, 0o600)
            with os.fdopen(fd, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(report, ensure_ascii=False) + "\n")
        except OSError:
            log.warning("cannot write delivery log")


def seeder_for(users_root):
    """Seeder for a given users root; source paths come from the hub environment."""
    return Seeder(src_root=os.environ.get("RELEASES_SRC_DIR", "/srv/curriculum/releases"),
                  welcome_src=os.environ.get("WELCOME_SRC_DIR", "/srv/curriculum/welcome"),
                  manifest=os.environ.get("CURRICULUM_MANIFEST", "/srv/curriculum/manifest.json"),
                  uid=int(os.environ.get("NOTEBOOK_UID", "1000")),
                  gid=int(os.environ.get("NOTEBOOK_GID", "1000")),
                  users_root=users_root)


def default_seeder():
    return seeder_for(os.environ["SEED_USERS_DIR"])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    usage = ("usage: python -m services.seeding backfill <users_dir> [student|worker]\n"
             "       python -m services.seeding user <users_dir> <username> [student|worker]\n"
             "       python -m services.seeding reclaim <users_dir> <username> <release_id>...")
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("backfill", "user", "reclaim"):
        raise SystemExit(usage)
    users_root = args[1]
    seeder = seeder_for(users_root)
    if args[0] == "user":
        group = args[3] if len(args) > 3 else "student"
        if group not in ("student", "worker"):
            raise SystemExit(usage)
        print(json.dumps(seeder.seed_user(args[2], course_group=group), ensure_ascii=False, indent=2))
    elif args[0] == "reclaim":
        print(json.dumps(seeder.reclaim(args[2], args[3:]), ensure_ascii=False, indent=2))
    else:
        group = args[2] if len(args) > 2 else "student"
        if group not in ("student", "worker"):
            raise SystemExit(usage)
        for name in sorted(os.listdir(users_root)):
            if USERNAME_RE.match(name) and os.path.isdir(os.path.join(users_root, name)):
                rep = seeder.seed_user(name, course_group=group)
                done = [r["release_id"] for r in rep["releases"] if r["status"] == "delivered"]
                print(f"{name}: {', '.join(done) if done else rep.get('status', 'ok')}")
