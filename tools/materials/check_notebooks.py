#!/usr/bin/env python3
"""Execute catalogued student notebooks in the existing image, offline and resource-limited.

This script never uses GPU, network, production Hub, or the student's home directory. Each notebook
runs through tools/execute_notebook.py, which copies it and referenced assets into a temporary folder.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CURRICULUM = ROOT / "curriculum"
TOOLS = ROOT / "tools"
CATALOG = CURRICULUM / "materials/catalog.json"


def main():
    doc = json.loads(CATALOG.read_text(encoding="utf-8"))
    failed = 0
    for row in doc["notebooks"]:
        path = (CURRICULUM / "materials" / row["file"]).resolve()
        if CURRICULUM.resolve() not in path.parents or not path.is_file():
            print("FAIL invalid notebook path:", row["id"])
            failed += 1
            continue
        notebook = json.loads(path.read_text(encoding="utf-8"))
        code_cells = sum(cell.get("cell_type") == "code" for cell in notebook.get("cells", []))
        command = (f"timeout 900 docker run --rm --network none --memory 4g --cpus 2 --pids-limit 128 "
                   f"-v {CURRICULUM}/materials/notebooks:/work:ro "
                   f"-v {TOOLS}/execute_notebook.py:/runner.py:ro "
                   f"-w /work ai-contest-notebook:stable python /runner.py /work/{path.name}")
        proc = subprocess.run(["sg", "docker", "-c", command], capture_output=True, text=True, timeout=960)
        output = (proc.stdout or "") + (proc.stderr or "")
        m = re.search(r"cells:\s*(\d+)\s+error outputs:\s*(\d+)", output)
        ok = proc.returncode == 0 and m and int(m.group(2)) == 0
        if ok:
            print(f"PASS {path.name}: {code_cells} code cells, {m.group(1)} total cells, 0 error outputs")
        else:
            print(f"FAIL {path.name}: return={proc.returncode}\n{output[-2000:]}")
            failed += 1
    print(f"{'PASS' if not failed else 'FAIL'} student notebook validation: {len(doc['notebooks'])-failed}/{len(doc['notebooks'])}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
