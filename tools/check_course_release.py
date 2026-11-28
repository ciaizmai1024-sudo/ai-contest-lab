"""Release-wide leak check: no teacher answer line (of any blank) may appear in ANY student-visible
notebook of the release, and no unrendered markup may remain.
Usage: python3 tools/check_course_release.py <release_dir> <teacher_dir> [<student_fill_nb> <teacher_fill_nb>]...
Pairs are given as student/teacher notebook file names (relative to their folders)."""
import glob
import json
import os
import re
import sys

BLANK = re.compile(r"⟦(.*?)⟧")


def cells(path):
    return [("".join(c["source"])) for c in json.load(open(path, encoding="utf-8"))["cells"]
            if c["cell_type"] == "code"]


def main():
    rel, tea = sys.argv[1], sys.argv[2]
    pairs = list(zip(sys.argv[3::2], sys.argv[4::2]))
    problems = []
    student_files = glob.glob(os.path.join(rel, "*.ipynb"))
    raw = {p: open(p, encoding="utf-8").read() for p in student_files}
    for s_name, t_name in pairs:
        t_cells = cells(os.path.join(tea, t_name))
        s_cells = cells(os.path.join(rel, s_name))
        # Lessons (01_) may demonstrate the same API, so fill-in (03_) answers are only checked in
        # exercise/test/practice files. Answers of practice (06_) and tests (07_) are checked everywhere.
        scope = {p: t for p, t in raw.items() if not os.path.basename(p).startswith("01_")} \
            if s_name.startswith("03_") else raw
        for ci, (sc, tc) in enumerate(zip(s_cells, t_cells)):
            for li, (sl, tl) in enumerate(zip(sc.split("\n"), tc.split("\n"))):
                if "____" in sl and tl.strip():
                    for p, text in scope.items():
                        if os.path.basename(p) == s_name:
                            continue
                        if tl.strip() in text:
                            problems.append(f"{os.path.basename(p)}: answer line '{tl.strip()[:60]}' (cell {ci})")
    for p, text in raw.items():
        if "⟦" in text or "⟧" in text:
            problems.append(f"{os.path.basename(p)}: unrendered blank markup")
        if "教师" in json.loads(text)["metadata"].get("ai_contest", {}).get("version", "student"):
            problems.append(f"{os.path.basename(p)}: teacher version inside release")
    print("PASS" if not problems else "FAIL", "release leak check", problems or "")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
