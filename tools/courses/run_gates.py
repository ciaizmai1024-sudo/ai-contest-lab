#!/usr/bin/env python3
"""Run the quality gates for one course day inside the student image and save the evidence.

  python3 tools/courses/run_gates.py day03-data-cleaning

Checks (all executed for real in ai-contest-notebook:stable):
  * every exercise pair: blank count, no answer leak at blank lines, student solution runs,
    teacher notebook runs from a clean kernel, filled student outputs == teacher outputs
  * bug-fix pair: every buggy cell FAILS, every fixed cell PASSES
  * lesson and teacher demo execute with zero error outputs
  * answers never appear in any student-visible notebook
Writes reports/courses/<release>_gates.log and <release>_gates.json.
"""
import datetime
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "shared"))
import course_manifest  # noqa: E402
IMAGE = os.environ.get("NB_IMAGE", "ai-contest-notebook:stable")


def docker(cmd, timeout=1800):
    p = subprocess.run(["sg", "docker", "-c",
                        f"timeout {timeout} docker run --rm -v {ROOT}:/work -w /work -u 1000 {IMAGE} {cmd}"],
                       capture_output=True, text=True, timeout=timeout + 120)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def main():
    rid = sys.argv[1]
    spec = json.load(open(os.path.join(ROOT, "tools", "courses", "gates", rid + ".json"), encoding="utf-8"))
    rel, tea = f"curriculum/releases/{rid}", f"teacher_resources/{rid}"
    results, log_lines = [], []

    for pair in spec["pairs"]:
        cmd = (f"python tools/check_notebooks.py --student {rel}/{pair['student']} "
               f"--teacher {tea}/{pair['teacher']} --blanks {pair['blanks']}")
        code, out = docker(cmd)
        lines = [l for l in out.splitlines() if l.startswith(("PASS", "FAIL"))]
        results.append({"check": f"{pair['student']} vs {pair['teacher']}",
                        "passed": code == 0, "detail": lines})
        log_lines.append(f"### {pair['student']} ({pair['blanks']} 空)\n" + "\n".join(lines))

    bf = spec["bugfix"]
    code, out = docker(f"python tools/check_bugfix.py {rel}/{bf['student']} {tea}/{bf['teacher']}")
    lines = [l for l in out.splitlines() if l.startswith(("PASS", "FAIL"))]
    results.append({"check": "错误修复: 错误代码必须报错, 修正代码必须通过", "passed": code == 0, "detail": lines})
    log_lines.append("### 错误修复\n" + "\n".join(lines))

    for f in spec.get("runnable", []):
        code, out = docker(f"python tools/execute_notebook.py {rel}/{f}")
        line = [l for l in out.splitlines() if "cells:" in l]
        results.append({"check": f"学生讲解可执行: {f}", "passed": code == 0, "detail": line})
        log_lines.append(f"### 执行 {f}\n" + "\n".join(line))
    for f in spec.get("teacher_runnable", []):
        code, out = docker(f"python tools/execute_notebook.py {tea}/{f}")
        line = [l for l in out.splitlines() if "cells:" in l]
        results.append({"check": f"教师演示可执行: {f}", "passed": code == 0, "detail": line})
        log_lines.append(f"### 执行 {f}\n" + "\n".join(line))

    pairs_flat = [x for p in spec["pairs"] for x in (p["student"], p["teacher"])]
    p = subprocess.run(["python3", os.path.join(ROOT, "tools/check_course_release.py"),
                        os.path.join(ROOT, rel), os.path.join(ROOT, tea)] + pairs_flat,
                       capture_output=True, text=True, timeout=300)
    results.append({"check": "跨文件答案泄露", "passed": p.returncode == 0,
                    "detail": [p.stdout.strip(), p.stderr.strip()]})
    log_lines.append("### 泄露检查\n" + (p.stdout.strip() or p.stderr.strip()))

    os.makedirs(os.path.join(ROOT, "reports", "courses"), exist_ok=True)
    ok = all(r["passed"] for r in results)
    image_id_run = subprocess.run(
        ["sg", "docker", "-c", f"docker image inspect {IMAGE} --format '{{{{.Id}}}}'"],
        capture_output=True, text=True, timeout=30)
    image_id = image_id_run.stdout.strip() if image_id_run.returncode == 0 else ""
    rel_root = os.path.join(ROOT, "curriculum", "releases", rid)
    summary = {
        "release_id": rid,
        "result": "PASS" if ok else "FAIL",
        "all_required_tests": bool(ok and results),
        "required_test_count": len(results),
        "release_checksum": course_manifest.tree_checksum(rel_root)["value"] if os.path.isdir(rel_root) else "",
        "notebook_image": IMAGE,
        "notebook_image_id": image_id,
        "executed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "checks": [{"check": r["check"], "result": "PASS" if r["passed"] else "FAIL",
                    "detail": r["detail"]} for r in results]}
    with open(os.path.join(ROOT, "reports", "courses", rid + "_gates.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "reports", "courses", rid + "_gates.log"), "w", encoding="utf-8") as fh:
        fh.write(f"release: {rid}\nimage: {IMAGE}\nresult: {'PASS' if ok else 'FAIL'}\n\n"
                 + "\n\n".join(log_lines) + "\n")
    for r in summary["checks"]:
        print(f"{r['result']:4} {r['check']}")
    print("GATES", "PASS" if ok else "FAIL", rid)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
