"""Quality gate for error-repair notebooks.
Each code cell is self-contained and ends with asserts. For every cell pair:
  student cell  must FAIL (the bug is real and reproducible)
  teacher cell  must PASS (the fix is correct)
Usage: python tools/check_bugfix.py <student.ipynb> <teacher.ipynb> [--cwd <folder>]"""
import json
import os
import subprocess
import sys
import tempfile


def code_cells(path):
    nb = json.load(open(path, encoding="utf-8"))
    return ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]


def run(src, cwd):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(src)
        name = f.name
    try:
        r = subprocess.run([sys.executable, name], cwd=cwd, capture_output=True, text=True, timeout=120)
        return r.returncode, (r.stderr or r.stdout).strip().splitlines()[-1:] if (r.stderr or r.stdout) else []
    finally:
        os.unlink(name)


def main():
    s, t = sys.argv[1], sys.argv[2]
    cwd = sys.argv[sys.argv.index("--cwd") + 1] if "--cwd" in sys.argv else os.path.dirname(os.path.abspath(s))
    sc, tc = code_cells(s), code_cells(t)
    assert len(sc) == len(tc), "cell count differs"
    bad = False
    for i, (a, b) in enumerate(zip(sc, tc)):
        if not a.strip():
            continue
        rc_s, msg_s = run(a, cwd)
        rc_t, msg_t = run(b, cwd)
        ok = rc_s != 0 and rc_t == 0
        bad |= not ok
        print("PASS" if ok else "FAIL", f"cell {i}: buggy_fails={rc_s != 0} fixed_passes={rc_t == 0}",
              msg_s[:1] if rc_s else "", msg_t[:1] if rc_t else "")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
