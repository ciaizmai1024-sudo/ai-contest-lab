"""Execute a notebook from a clean kernel in a temp copy of its folder, then write outputs back.
Usage (inside image): python tools/execute_notebook.py <path.ipynb> [--inplace]"""
import os
import shutil
import sys
import tempfile

import nbclient
import nbformat

src = sys.argv[1]
inplace = "--inplace" in sys.argv
nb = nbformat.read(src, as_version=4)
work = tempfile.mkdtemp()
folder = os.path.dirname(os.path.abspath(src))
for name in os.listdir(folder):
    p = os.path.join(folder, name)
    if os.path.isdir(p):
        shutil.copytree(p, os.path.join(work, name))
    elif not name.endswith(".ipynb"):
        shutil.copy2(p, os.path.join(work, name))
client = nbclient.NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": work}})
client.execute()
errors = [c for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "error"]
print("cells:", len(nb.cells), "error outputs:", len(errors))
if inplace and not errors:
    nbformat.write(nb, src)
    print("outputs written to", src)
sys.exit(1 if errors else 0)
