"""Quality gate for student/teacher notebook pairs.

Usage (inside the notebook image, so the code really runs):
  python tools/check_notebooks.py --student S.ipynb --teacher T.ipynb --blanks 8
Checks:
  1. student blank count == --blanks, and teacher has no blanks
  2. student notebook does not contain any teacher answer line at a blank position (no leak)
  3. filling every blank with the teacher line, then running the student copy, gives the same
     outputs as the teacher notebook (proves the student version is solvable and consistent)
  4. the teacher notebook executes from a clean kernel without errors
Exit code 1 on any failure. Prints PASS/FAIL per check."""
import argparse
import copy
import os
import shutil
import sys
import tempfile

import nbclient
import nbformat


def execute(nb, folder):
    work = tempfile.mkdtemp()
    for name in os.listdir(folder):  # copy the whole release folder: data files, sub-folders, notebooks
        p = os.path.join(folder, name)
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(work, name))
        elif not name.endswith(".ipynb"):
            shutil.copy2(p, os.path.join(work, name))
    client = nbclient.NotebookClient(nb, timeout=900, kernel_name="python3",
                                     resources={"metadata": {"path": work}})
    client.execute()
    return nb


def text_outputs(nb):
    out = []
    for c in nb.cells:
        if c.cell_type != "code":
            continue
        for o in c.get("outputs", []):
            if o.get("output_type") == "stream":
                out.append("".join(o["text"]).strip())
            elif o.get("output_type") == "execute_result":
                out.append(str(o["data"].get("text/plain", "")).strip())
    return out


def _err(e):
    """nbclient's message is only 'An error occurred while executing a cell'; show the real exception."""
    text = str(e)
    cause = getattr(e, "traceback", None) or ""
    lines = [l.strip() for l in str(cause).splitlines() if l.strip()]
    tail = " ".join(lines[-2:]) if lines else text.strip().splitlines()[-1] if text.strip() else ""
    code = getattr(e, "source", "") or ""
    cell_line = code.strip().splitlines()[-1] if code.strip() else ""
    return (f"{tail[:200]} || cell: {cell_line[:120]}")[:420]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--student", required=True)
    ap.add_argument("--teacher", required=True)
    ap.add_argument("--blanks", type=int, required=True)
    a = ap.parse_args()
    results = []

    st = nbformat.read(a.student, as_version=4)
    te = nbformat.read(a.teacher, as_version=4)
    folder_s = os.path.dirname(os.path.abspath(a.student))
    folder_t = os.path.dirname(os.path.abspath(a.teacher))

    # pair code cells in order
    s_code = [c for c in st.cells if c.cell_type == "code"]
    t_code = [c for c in te.cells if c.cell_type == "code"]
    assert len(s_code) == len(t_code), "student/teacher cell count differs"

    blank_pairs = []  # (cell_index, line_index, teacher_line)
    for ci, (sc, tc) in enumerate(zip(s_code, t_code)):
        s_lines = sc.source.split("\n")
        t_lines = tc.source.split("\n")
        assert len(s_lines) == len(t_lines), f"cell {ci}: line count differs"
        for li, sl in enumerate(s_lines):
            if "____" in sl:
                blank_pairs.append((ci, li, t_lines[li]))

    n = len(blank_pairs)
    results.append(("blank count == %d" % a.blanks, n == a.blanks, f"found {n}"))

    t_blank = sum(1 for c in t_code if "____" in c.source)
    results.append(("teacher has no blanks", t_blank == 0, f"found {t_blank}"))

    # Leak: the teacher's answer for a blank must not be sitting verbatim in the student's own file.
    # Exception: a line repeated 2+ times in the same notebook is shared boilerplate that the
    # exercise shows on purpose (e.g. "plt.figure(figsize=(6, 3))", "import pandas as pd").
    from collections import Counter
    own = Counter(ln.strip() for c in s_code for ln in c.source.split("\n")
                  if ln.strip() and "____" not in ln)
    leaks, boiler = [], []
    for ci, li, tl in blank_pairs:
        code = tl.strip()
        n_own = own.get(code, 0)
        if n_own == 0:
            continue
        if n_own >= 2:
            boiler.append(code)
        else:
            leaks.append(code)
    results.append(("no answer leak at blank positions", not leaks,
                    ("; ".join(leaks)[:200] or f"none (shared boilerplate: {len(set(boiler))})")))

    # fill blanks with teacher lines, run, compare with teacher outputs
    filled = copy.deepcopy(st)
    fc = [c for c in filled.cells if c.cell_type == "code"]
    for ci, li, tl in blank_pairs:
        lines = fc[ci].source.split("\n")
        lines[li] = t_code[ci].source.split("\n")[li]
        fc[ci].source = "\n".join(lines)
        fc[ci].outputs = []
    try:
        execute(filled, folder_s)
        ok_fill = True
        msg = "ran"
    except Exception as e:  # noqa: BLE001
        ok_fill = False
        msg = _err(e)
    results.append(("student solution (blanks filled) runs", ok_fill, msg))

    t_exec = copy.deepcopy(te)
    try:
        execute(t_exec, folder_t)
        t_ok = True
        t_msg = "ran from clean kernel"
    except Exception as e:  # noqa: BLE001
        t_ok, t_msg = False, _err(e)
    results.append(("teacher notebook runs from clean kernel", t_ok, t_msg))
    if ok_fill and t_ok:
        same = text_outputs(filled) == text_outputs(t_exec)
        results.append(("filled student outputs == teacher outputs", same, ""))

    failed = False
    for name, ok, detail in results:
        print(("PASS" if ok else "FAIL"), name, "-", detail)
        failed |= not ok
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
