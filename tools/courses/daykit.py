"""Course kit: one day of teaching material, built and checked the same way every time.

A day is a dict:
  id            release id, e.g. "day03-data-cleaning"
  module, day, title, difficulty, minutes, knowledge_points, prerequisites
  dest          destination folder inside the student's work directory
  note          shown in every notebook (kept short)
  lesson        cells for 01_知识点讲解 (Chinese explanation + runnable minimal examples)
  demo_extra    extra cells appended to the teacher demo (teaching hints)
  exercises     {"03_函数名填空": cells, "04_参数填空": cells, "05_完整代码补全": cells, ...}
                 each cell may use ⟦⟧ / ⦇⦈ / ⦃⦄ markup - the student sees ____
  bugfix        (cells, fixed_cells) - 5+ buggy snippets and their fixed versions
  practice      cells for 07_独立实训
  test          cells for 08_限时测试
  data          {filename: text} written into data/ of both trees

Output layout:
  curriculum/releases/<id>/     student-visible (01, 03, 04, 05, 06, 07, 08, README, data/)
  teacher_resources/<id>/       teacher only (02_教师演示 + one answer notebook per exercise + data/)
  tools/courses/gates/<id>.json what the quality gate must check (pairs and blank counts,
                                taken from the markup itself, never hand-counted)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbkit import build, count_blanks, student_cells, teacher_cells  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RELEASES = os.path.join(ROOT, "curriculum", "releases")
TEACHER = os.path.join(ROOT, "teacher_resources")
GATES = os.path.join(ROOT, "tools", "courses", "gates")

# student file -> teacher answer file for each exercise set
ANSWER_NAMES = {"03_函数名填空": "03_函数名填空答案", "04_参数填空": "04_参数填空答案",
                "05_完整代码补全": "05_完整代码补全答案", "06_错误修复": "06_错误修复答案",
                "07_独立实训": "07_独立实训参考答案", "08_限时测试": "08_测试参考答案"}


def build_day(day):
    rid = day["id"]
    rel = os.path.join(RELEASES, rid)
    tea = os.path.join(TEACHER, rid)
    meta = lambda v: {"release": rid, "version": v, "day": day["day"], "module": day["module"]}  # noqa: E731

    for path in (rel, tea):
        os.makedirs(os.path.join(path, "data"), exist_ok=True)
    for name, text in day.get("data", {}).items():
        for path in (rel, tea):
            full = os.path.join(path, "data", name)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(text)

    student, teacher, gates = {}, {}, []

    build(os.path.join(rel, "01_知识点讲解.ipynb"), student_cells(day["lesson"]), meta("student"))
    demo = day["lesson"] + day.get("demo_extra", [])
    build(os.path.join(tea, "02_教师演示.ipynb"), teacher_cells(demo), meta("teacher"))
    student["01_知识点讲解"] = day["lesson"]

    for name, cells in day["exercises"].items():
        build(os.path.join(rel, name + ".ipynb"), student_cells(cells), meta("student"))
        build(os.path.join(tea, ANSWER_NAMES[name] + ".ipynb"), teacher_cells(cells), meta("teacher"))
        n = count_blanks(cells)
        student[name] = cells
        gates.append({"student": name + ".ipynb", "teacher": ANSWER_NAMES[name] + ".ipynb", "blanks": n})

    bugs, fixed = day["bugfix"]
    build(os.path.join(rel, "06_错误修复.ipynb"), student_cells(bugs), meta("student"))
    build(os.path.join(tea, "06_错误修复答案.ipynb"), teacher_cells(fixed), meta("teacher"))

    for key, cells in day.get("extra_teacher", {}).items():
        build(os.path.join(tea, key + ".ipynb"), teacher_cells(cells), meta("teacher"))

    with open(os.path.join(rel, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(day["readme"])

    os.makedirs(GATES, exist_ok=True)
    spec = {"release_id": rid, "pairs": gates,
            "bugfix": {"student": "06_错误修复.ipynb", "teacher": "06_错误修复答案.ipynb"},
            "runnable": ["01_知识点讲解.ipynb"],
            "teacher_runnable": ["02_教师演示.ipynb"]}
    with open(os.path.join(GATES, rid + ".json"), "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=2)
    return rel, tea, spec
