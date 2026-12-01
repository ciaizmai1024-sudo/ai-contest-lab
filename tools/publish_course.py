#!/usr/bin/env python3
"""Publish / update a course release in curriculum/manifest.json.

Examples:
  python3 tools/publish_course.py day03-data-cleaning --module module1 --day 3 \\
      --title "数据质量分析与清洗" --dest "模块一专项训练/Day03_数据清洗" \\
      --minutes 240 --difficulty 入门 --kp numpy,缺失值
  python3 tools/publish_course.py day03-data-cleaning --retract
  python3 tools/publish_course.py --check            # verify every published release on disk

The quality gates run inside the student image (docker). They are mandatory unless --skip-gates
is given, in which case the reason MUST be recorded with --skip-gates-reason (audit trail).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "shared"))
import course_manifest as cm  # noqa: E402

MANIFEST = os.path.join(ROOT, "curriculum", "manifest.json")
RELEASES = os.path.join(ROOT, "curriculum", "releases")
IMAGE = os.environ.get("NB_IMAGE", "ai-contest-notebook:stable")
# pairs of (student notebook, teacher answer notebook, blank count) are declared per course
GATE_PAIRS = "--pair 03_函数名填空.ipynb:03_函数名填空答案.ipynb:6"


def scan(release_id):
    root = os.path.join(RELEASES, release_id)
    if not os.path.isdir(root):
        raise SystemExit(f"no such release: {root}")
    notebooks, datasets = [], []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for f in sorted(filenames):
            rel = os.path.relpath(os.path.join(dirpath, f), root)
            if f.endswith(".ipynb"):
                notebooks.append(rel)
            elif f.endswith((".csv", ".tsv", ".png", ".jpg", ".jpeg", ".txt", ".json", ".pth", ".pt", ".pdf", ".docx")):
                datasets.append(rel)
    return root, notebooks, datasets


def run_gates(release_id, pairs):
    """Run the notebook quality gates in the student image. Returns list of (label, ok, tail)."""
    results = []
    for spec in pairs:
        student, teacher, blanks = spec.split(":")
        cmd = ["sg", "docker", "-c",
               f"timeout 900 docker run --rm -v {ROOT}:/work -w /work -u 1000 {IMAGE} "
               f"python tools/check_notebooks.py --student curriculum/releases/{release_id}/{student} "
               f"--teacher teacher_resources/{release_id}/{teacher} --blanks {blanks}"]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        out = (p.stdout or "") + (p.stderr or "")
        results.append((spec, p.returncode == 0, out.strip().splitlines()[-1] if out.strip() else ""))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("release_id", nargs="?")
    ap.add_argument("--check", action="store_true", help="verify checksums and files of published releases")
    ap.add_argument("--module", default="module1")
    ap.add_argument("--day", type=int, default=0)
    ap.add_argument("--title", default="")
    ap.add_argument("--desc", default="")
    ap.add_argument("--dest", default="")
    ap.add_argument("--version", default="1")
    ap.add_argument("--minutes", type=int, default=0)
    ap.add_argument("--difficulty", default="入门")
    ap.add_argument("--kp", default="", help="comma separated knowledge point tags")
    ap.add_argument("--prereq", default="", help="comma separated release_ids")
    ap.add_argument("--pair", action="append", default=[], help="student:teacher:blanks quality gate")
    ap.add_argument("--quality-report", default="", help="full PASS report JSON with matching release checksum and image ID")
    ap.add_argument("--skip-gates", action="store_true")
    ap.add_argument("--skip-gates-reason", default="")
    ap.add_argument("--retract", action="store_true")
    ap.add_argument("--publish", action="store_true", default=True)
    ap.add_argument("--no-publish", dest="publish", action="store_false")
    args = ap.parse_args()

    releases = cm.load_all(MANIFEST) if os.path.exists(MANIFEST) else []
    by_id = {r["release_id"]: r for r in releases}

    if args.check:
        bad = []
        for entry in cm.load(MANIFEST):
            root = os.path.join(RELEASES, entry["release_id"])
            if not os.path.isdir(root):
                bad.append(f"{entry['release_id']}: files missing")
                continue
            if not cm.verify_checksum(entry, RELEASES):
                bad.append(f"{entry['release_id']}: checksum mismatch")
        print("CHECK FAIL " + "; ".join(bad) if bad else "PASS manifest check "
              f"({len(cm.load(MANIFEST))} published releases)")
        return 1 if bad else 0

    if not args.release_id:
        raise SystemExit(__doc__)

    root, notebooks, datasets = scan(args.release_id)
    entry = by_id.get(args.release_id, {})
    entry.update({
        "release_id": args.release_id,
        "module": args.module,
        "day": args.day,
        "title": args.title or entry.get("title", ""),
        "description": args.desc or entry.get("description", ""),
        "version": args.version,
        "destination": args.dest or entry.get("destination", ""),
        "knowledge_points": [k for k in args.kp.split(",") if k] or entry.get("knowledge_points", []),
        "prerequisites": [k for k in args.prereq.split(",") if k] or entry.get("prerequisites", []),
        "notebooks": notebooks,
        "datasets": datasets,
        "estimated_minutes": args.minutes or entry.get("estimated_minutes", 0),
        "difficulty": args.difficulty,
    })
    entry["checksum"] = cm.tree_checksum(root)

    if args.retract:
        entry["published"] = False
    else:
        gates = []
        if args.quality_report:
            report_path = os.path.realpath(os.path.join(ROOT, args.quality_report))
            if os.path.commonpath([ROOT, report_path]) != ROOT or not os.path.isfile(report_path):
                raise SystemExit("quality report must be an existing file inside this repository")
            report = json.load(open(report_path, encoding="utf-8"))
            current = cm.tree_checksum(root)
            if (report.get("release_id") != args.release_id or report.get("result") != "PASS"
                    or not report.get("all_required_tests")
                    or report.get("release_checksum") != current.get("value")
                    or not report.get("notebook_image_id") or not report.get("executed_at_utc")):
                print("NOT PUBLISHED: quality report missing/failing or stale for current release tree")
                return 1
            report_sha = cm.file_sha256(report_path)
            entry["quality_gates"] = [{
                "result": "PASS", "report": os.path.relpath(report_path, ROOT),
                "report_sha256": report_sha, "release_checksum": current["value"],
                "notebook_image": report["notebook_image"],
                "notebook_image_id": report["notebook_image_id"],
                "executed_at_utc": report["executed_at_utc"],
                "required_test_count": report["required_test_count"],
                "teacher_answers_validated": True}]
        elif args.pair and not args.skip_gates:
            gates = run_gates(args.release_id, args.pair)
            for spec, ok, tail in gates:
                print(("GATE PASS " if ok else "GATE FAIL ") + spec + (" | " + tail if tail else ""))
            if not all(ok for _, ok, _ in gates):
                print("NOT PUBLISHED: quality gates failed")
                return 1
            # Pair-only legacy validation does not constitute the complete day gate set.
            # Keep the artifact publishable only when explicitly identified as unverified.
            entry["quality_gates"] = [{"pair": s, "result": "UNVERIFIED",
                                       "reason": "pair-only validation; no bound full quality report"}
                                      for s, _, _ in gates]
        elif args.skip_gates:
            if not args.skip_gates_reason:
                raise SystemExit("--skip-gates requires --skip-gates-reason (audit trail)")
            entry["quality_gates"] = [{"pair": "none", "result": "UNVERIFIED",
                                       "reason": args.skip_gates_reason}]
        elif not args.pair:
            print("NOT PUBLISHED: supply a full --quality-report or explicitly mark emergency release UNVERIFIED")
            return 1
        entry["published"] = bool(args.publish)
    entry = cm.validate(entry)
    by_id[args.release_id] = entry
    cm.save(MANIFEST, list(by_id.values()))
    print(f"{'published' if entry['published'] else 'retracted'} {args.release_id} "
          f"-> {entry['destination']} ({entry['checksum']['files']} files, "
          f"sha256 {entry['checksum']['value'][:12]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
