"""Security behaviour of the course delivery code (hub/services/seeding.py).
Runs on the host (no docker needed): the same code path runs as root in the hub, but the
protections under test (no symlink following, no overwrite, locking, logging) are uid independent.
"""
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "hub"))
sys.path.insert(0, os.path.join(ROOT, "shared"))
from services import seeding  # noqa: E402

import course_manifest as cm  # noqa: E402


def make_env():
    tmp = tempfile.mkdtemp(prefix="seedtest")
    users = os.path.join(tmp, "users")
    src = os.path.join(tmp, "releases")
    os.makedirs(os.path.join(src, "day01", "sub"))
    for path, body in [("01_讲解.ipynb", "{}"), ("03_填空.ipynb", "blank"), ("sub/data.csv", "a,b")]:
        with open(os.path.join(src, "day01", path), "w") as fh:
            fh.write(body)
    manifest = os.path.join(tmp, "manifest.json")
    cm.save(manifest, [{"release_id": "day01", "module": "m", "day": 1, "title": "t",
                        "version": "1", "notebooks": [], "datasets": [], "published": True,
                        "destination": "模块一/Day01", "checksum": cm.tree_checksum(os.path.join(src, "day01"))}])
    seeder = seeding.Seeder(src_root=src, welcome_src=os.path.join(tmp, "welcome"),
                           manifest=manifest, uid=os.getuid(), gid=os.getgid(), users_root=users)
    return tmp, users, src, seeder


class Seeding(unittest.TestCase):
    def test_named_package_does_not_merge_with_personal_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, home = Path(tmp) / 'source', Path(tmp) / 'users'
            source.mkdir()
            (source / 'new.txt').write_text('package')
            personal = home / 'stu' / '同名练习'
            personal.mkdir(parents=True)
            (personal / 'mine.txt').write_text('work')
            manifest = Path(tmp) / 'manifest.json'
            manifest.write_text('{"releases": []}')
            s = seeding.Seeder(src_root=tmp, welcome_src='', manifest=str(manifest),
                               uid=os.getuid(), gid=os.getgid(), users_root=str(home))
            pkg = {'id': 'pack-example', 'group': 'student', 'title': '同名练习', 'layout': 'named', 'bytes': 7}
            with patch.dict(os.environ, {'PRACTICE_PACKAGES_DIR': tmp}), \
                    patch('practice_packages.packages', return_value=[pkg]), \
                    patch('practice_packages.active_payload', return_value=seeding.contextlib.nullcontext(source)), \
                    patch('practice_packages.MIN_FREE', 0):
                self.assertEqual(s.seed_user('stu')['releases'][0]['status'], 'skipped')
                self.assertEqual(sorted(f.name for f in personal.iterdir()), ['mine.txt'])
                self.assertEqual(s.seed_user('stu2')['releases'][0]['status'], 'delivered')
                target = home / 'stu2' / '同名练习' / 'new.txt'
                target.write_text('edited')
                self.assertEqual(s.seed_user('stu2')['releases'][0]['status'], 'up-to-date')
                self.assertEqual(target.read_text(), 'edited')

    def test_01_delivery_and_no_overwrite(self):
        tmp, users, _, seeder = make_env()
        os.makedirs(os.path.join(users, "stu"))
        rep = seeder.seed_user("stu")
        leaf = os.path.join(users, "stu", "模块一", "Day01")
        self.assertEqual(rep["status"], "ok", rep)
        self.assertEqual([r["status"] for r in rep["releases"]], ["delivered"])
        self.assertEqual(open(os.path.join(leaf, "03_填空.ipynb")).read(), "blank")
        # student edits the answer sheet: a later delivery must not revert it
        open(os.path.join(leaf, "03_填空.ipynb"), "w").write("student work")
        os.makedirs(os.path.join(tmp, "users", "stu", "模块一", "Day01"), exist_ok=True)
        rep2 = seeder.seed_user("stu")
        self.assertEqual([r["status"] for r in rep2["releases"]], ["up-to-date"])
        self.assertEqual(open(os.path.join(leaf, "03_填空.ipynb")).read(), "student work")
        # delivery log written outside the student folder
        self.assertTrue(os.path.isfile(os.path.join(tmp, ".seed_state", "deliveries.jsonl")))

    def test_worker_delivery_is_group_scoped(self):
        tmp, users, src, seeder = make_env()
        worker_dir = os.path.join(src, "worker")
        os.makedirs(worker_dir)
        with open(os.path.join(worker_dir, "training.ipynb"), "w") as fh:
            fh.write("worker-course")
        manifest = os.path.join(tmp, "manifest.json")
        entries = [
            {"release_id":"day01","module":"m","day":1,"title":"student","version":"1",
             "notebooks":[],"published":True,"destination":"student/course",
             "checksum":cm.tree_checksum(os.path.join(src,"day01"))},
            {"release_id":"worker","module":"m","day":1,"title":"worker","version":"1",
             "notebooks":[],"published":True,"destination":"worker/course","groups":["worker"],
             "checksum":cm.tree_checksum(worker_dir)},
        ]
        cm.save(manifest, entries)
        scoped = seeding.Seeder(src_root=src,welcome_src=os.path.join(tmp,"welcome"),manifest=manifest,
                                uid=os.getuid(),gid=os.getgid(),users_root=users)
        os.makedirs(os.path.join(users,"wrk"))
        report = scoped.seed_user("wrk", course_group="worker")
        self.assertEqual([x["release_id"] for x in report["releases"]], ["worker"])
        self.assertTrue(os.path.isfile(os.path.join(users,"wrk","worker","course","training.ipynb")))
        self.assertFalse(os.path.exists(os.path.join(users,"wrk","student")))

    def test_02_deleted_files_come_back_and_reclaim_works(self):
        tmp, users, _, seeder = make_env()
        os.makedirs(os.path.join(users, "stu"))
        seeder.seed_user("stu")
        leaf = os.path.join(users, "stu", "模块一", "Day01")
        os.remove(os.path.join(leaf, "01_讲解.ipynb"))
        open(os.path.join(leaf, "03_填空.ipynb"), "w").write("student work kept")
        # self-heal: a deleted course file is re-added at the next login, edited files are kept
        rep = seeder.seed_user("stu")
        self.assertEqual([r["status"] for r in rep["releases"]], ["delivered"], rep)
        self.assertEqual(open(os.path.join(leaf, "01_讲解.ipynb")).read(), "{}")
        self.assertEqual(open(os.path.join(leaf, "03_填空.ipynb")).read(), "student work kept")
        os.remove(os.path.join(leaf, "01_讲解.ipynb"))
        rep = seeder.reclaim("stu", ["day01"])
        self.assertEqual([r["status"] for r in rep["releases"]], ["delivered"])
        self.assertTrue(os.path.isfile(os.path.join(leaf, "01_讲解.ipynb")))

    def test_03_symlinked_parent_dir_is_not_followed(self):
        tmp, users, _, seeder = make_env()
        outside = os.path.join(tmp, "outside")
        os.makedirs(os.path.join(users, "stu"))
        os.makedirs(outside)
        os.symlink(outside, os.path.join(users, "stu", "模块一"))
        rep = seeder.seed_user("stu")
        self.assertEqual(rep["releases"][0]["status"], "skipped", rep)
        self.assertEqual(os.listdir(outside), [], "nothing was written outside the student folder")

    def test_04_symlinked_user_root_is_refused(self):
        tmp, users, _, seeder = make_env()
        outside = os.path.join(tmp, "home")
        os.makedirs(outside)
        os.makedirs(users)
        os.symlink(outside, os.path.join(users, "stu"))
        rep = seeder.seed_user("stu")
        self.assertIn(rep["status"], ("error", "rejected"), rep)
        self.assertEqual(os.listdir(outside), [])

    def test_05_symlink_file_is_never_written_through(self):
        tmp, users, _, seeder = make_env()
        leaf_parent = os.path.join(users, "stu", "模块一", "Day01")
        os.makedirs(leaf_parent)
        outside = os.path.join(tmp, "victim.txt")
        open(outside, "w").write("precious")
        os.symlink(outside, os.path.join(leaf_parent, "03_填空.ipynb"))
        seeder.seed_user("stu")
        self.assertEqual(open(outside).read(), "precious", "symlink target content was overwritten")

    def test_06_manifest_rejects_escapes(self):
        for bad in ("../elsewhere", "/abs", "a/../../b", ""):
            with self.assertRaises(cm.ManifestError):
                cm.validate({"release_id": "x1", "destination": bad, "title": "t", "module": "m",
                             "day": 1, "version": "1", "notebooks": []})

    def test_07_checksum_mismatch_blocks_delivery(self):
        tmp, users, src, seeder = make_env()
        os.makedirs(os.path.join(users, "stu"))
        open(os.path.join(src, "day01", "03_填空.ipynb"), "w").write("tampered after publishing")
        rep = seeder.seed_user("stu")
        self.assertEqual(rep["releases"][0]["status"], "skipped", rep)
        self.assertIn("checksum", rep["releases"][0]["reason"])

    def test_08_concurrent_deliveries_are_safe(self):
        tmp, users, _, seeder = make_env()
        os.makedirs(os.path.join(users, "stu"))
        reps, err = [], []

        def run():
            try:
                reps.append(seeder.seed_user("stu"))
            except Exception as exc:  # noqa: BLE001
                err.append(exc)

        threads = [threading.Thread(target=run) for _ in range(4)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(err, [])
        statuses = [r["releases"][0]["status"] for r in reps if r.get("releases")]
        self.assertTrue(all(r["status"] in ("ok", "busy") for r in reps), reps)
        self.assertIn("delivered", statuses, statuses)
        leaf = os.path.join(users, "stu", "模块一", "Day01")
        self.assertEqual(open(os.path.join(leaf, "03_填空.ipynb")).read(), "blank")
        self.assertEqual(sorted(os.listdir(leaf)), sorted(["01_讲解.ipynb", "03_填空.ipynb", "sub",
                                                           ".seeded_day01"]))

    def test_09_bad_username_and_retry_after_failure(self):
        tmp, users, _, seeder = make_env()
        self.assertEqual(seeder.seed_user("../evil")["status"], "rejected")
        self.assertEqual(seeder.seed_user("ab")["status"], "rejected")
        os.makedirs(os.path.join(users, "stu"))
        os.mkdir(os.path.join(users, "stu", "模块一"), 0o555)   # read-only: cannot create Day01
        first = seeder.seed_user("stu")
        self.assertIn(first["releases"][0]["status"], ("skipped", "error"), first)
        os.chmod(os.path.join(users, "stu", "模块一"), 0o755)
        retry = seeder.seed_user("stu")
        self.assertEqual(retry["releases"][0]["status"], "delivered", retry)
        os.chmod(os.path.join(users, "stu", "模块一"), 0o755)

    def test_09b_no_descriptor_leak(self):
        """每次下发都会开很多目录 fd; 必须全部关掉, 否则 Hub 会 EMFILE 崩掉 (今天真实发生过)。"""
        tmp, users, _, seeder = make_env()
        os.makedirs(os.path.join(users, "stu"))

        def open_fds():
            return len(os.listdir("/proc/self/fd"))

        seeder.seed_user("stu")                 # warm the path
        before = open_fds()
        for _ in range(30):
            seeder.seed_user("stu")
        after = open_fds()
        self.assertLessEqual(after - before, 5, f"descriptors leaked: {before} -> {after}")

    def test_10_no_lock_left_behind_after_delivery(self):
        tmp, users, _, seeder = make_env()
        os.makedirs(os.path.join(users, "stu"))
        seeder.seed_user("stu")
        locks = [f for f in os.listdir(os.path.join(tmp, ".seed_state")) if f.endswith(".seedlock")]
        self.assertEqual(locks, [])


if __name__ == "__main__":
    unittest.main()
