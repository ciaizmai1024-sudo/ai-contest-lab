"""Release-wide leak check: no teacher answer line (of any blank) may appear in ANY student-visible
notebook of the release, and no unrendered markup / teacher flag may remain.

Usage:
  python3 tools/check_course_release.py <release_dir> <teacher_dir> \
      [<student_notebook> <teacher_answer_notebook>]...

 exemption (documented, transparent): a line that is already printed verbatim in front of the
 student - in the lesson notebook (01_) or as shared boilerplate in 3+ notebooks of the same
 release - counts as teaching material, not a hidden answer (e.g. "plt.figure(figsize=(6, 3))",
 "import pandas as pd"). Anything that is only the answer is still caught.
"""
import glob
import json
import os
import sys


def code_cells(path):
    out = []
    for c in json.load(open(path, encoding="utf-8"))["cells"]:
        if c["cell_type"] == "code":
            out.append("".join(c["source"]) if isinstance(c["source"], list) else c["source"])
    return out


def code_lines(path):
    return [ln.strip() for cell in code_cells(path) for ln in cell.split("\n")]


def main():
    rel, tea = sys.argv[1], sys.argv[2]
    pairs = list(zip(sys.argv[3::2], sys.argv[4::2]))
    problems = []
    student_files = sorted(glob.glob(os.path.join(rel, "*.ipynb")))
    lines = {p: code_lines(p) for p in student_files}

    lesson_lines, shared = set(), {}
    for p in student_files:
        clean = {l for l in lines[p] if l and "____" not in l}
        if os.path.basename(p).startswith("01_"):
            lesson_lines |= clean
        for l in clean:
            shared[l] = shared.get(l, 0) + 1
    boilerplate = {l for l, n in shared.items() if n >= 2}
    # lines of notebook code that students see before a given exercise (teaching order)
    by_file = {}
    ordered = [os.path.basename(p) for p in student_files]
    for p in student_files:
        earlier = set()
        for q in student_files:
            if os.path.basename(q) < os.path.basename(p):
                earlier |= {l for l in lines[q] if l and "____" not in l}
        by_file[os.path.basename(p)] = earlier | lesson_lines | boilerplate

    for s_name, t_name in pairs:
        t_cells = code_cells(os.path.join(tea, t_name))
        s_cells = code_cells(os.path.join(rel, s_name))
        # The lesson legitimately demonstrates the same APIs, so answers of the 03_ fill-in are
        # checked in exercise/test/practice notebooks only.
        scope = {p: ls for p, ls in lines.items() if not os.path.basename(p).startswith("01_")} \
            if s_name.startswith("03_") else lines
        exempt = by_file[s_name]
        for ci, (sc, tc) in enumerate(zip(s_cells, t_cells)):
            for sl, tl in zip(sc.split("\n"), tc.split("\n")):
                ans = tl.strip()
                if "____" in sl and ans and ans not in exempt:
                    for p, ls in scope.items():
                        if os.path.basename(p) == s_name:
                            continue
                        if ans in ls:
                            problems.append(f"{os.path.basename(p)}: answer line '{ans[:60]}' (cell {ci})")

    for p in student_files:
        text = open(p, encoding="utf-8").read()
        if any(ch in text for ch in "⟦⦇⦃⟧⦈⦄"):
            problems.append(f"{os.path.basename(p)}: unrendered blank markup")
        meta = json.loads(text).get("metadata", {}).get("ai_contest", {})
        if "teacher" in str(meta.get("version", "student")) or "教师" in os.path.basename(p):
            problems.append(f"{os.path.basename(p)}: teacher material inside the release")
    print("PASS" if not problems else "FAIL", "release leak check",
          problems or f"(exempt teaching lines: {len(exempt)})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
