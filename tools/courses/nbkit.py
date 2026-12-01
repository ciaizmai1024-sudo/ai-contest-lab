"""Shared helpers for building course notebooks.

Markup inside code cells (teacher version keeps the answer, student version shows ____):
  ⟦ ... ⟧   完整代码补全 (the whole expression is missing)
  ⦇ ... ⦈   函数名填空  (only the function / attribute name is missing)
  ⦃ ... ⦄   参数填空    (only the arguments are missing)
Never hide a whole line's assignment target: each line may contain at most ONE blank, so the
student and the teacher notebook line up cell by cell (the quality gate relies on that)."""
import os
import re
import uuid

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

MARKUPS = (re.compile(r"⟦(.*?)⟧"), re.compile(r"⦇(.*?)⦈"), re.compile(r"⦃(.*?)⦄"))
BLANK = MARKUP_ALL = re.compile(r"[⟦⦇⦃](.*?)[⟧⦈⦄]")
LEFT = "⟦⦇⦃"
RIGHT = "⟧⦈⦄"


def render(src, teacher):
    if teacher:
        for rx in MARKUPS:
            src = rx.sub(r"\1", src)
        return src
    out = []
    for line in src.split("\n"):
        found = sum(len(rx.findall(line)) for rx in MARKUPS)
        assert found <= 1, f"more than one blank on a line: {line}"
        for rx in MARKUPS:
            line = rx.sub("____", line)
        out.append(line)
    return "\n".join(out)


def build(path, cells, meta):
    """cells: list of ("md", text) or ("code", text). Code markup is rendered per version."""
    nb_cells = []
    for kind, text in cells:
        assert not any(ch in text for ch in LEFT + RIGHT), f"unrendered blank markup in {path}: {text[:80]}"
        if kind == "md":
            nb_cells.append(new_markdown_cell(text))
        else:
            nb_cells.append(new_code_cell(text))
    nb = new_notebook(cells=nb_cells, metadata={
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "ai_contest": meta})
    for c in nb.cells:
        c["id"] = uuid.uuid4().hex[:8]
    nbformat.validate(nb)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    nbformat.write(nb, path)
    return path


INLINE_BACKEND = '''if os.environ.get("AI_CONTEST_HEADLESS_TEST") != "1":
    from IPython import get_ipython
    _ip = get_ipython()
    if _ip is not None:
        _ip.run_line_magic("matplotlib", "inline")'''


def _interactive_backend(src):
    # Generators historically embedded Agg in lesson/exercise cells, hiding figures in JupyterLab.
    # Interactive notebooks use IPython's inline backend; headless quality tests set
    # AI_CONTEST_HEADLESS_TEST=1 and MPLBACKEND=Agg before kernel startup.
    for call in ("matplotlib.use('Agg')", 'matplotlib.use("Agg")'):
        if call in src:
            src=src.replace(call,INLINE_BACKEND)
            src="import os\n"+src
    return src


def student_cells(cells):
    return [(k, _interactive_backend(render(t, False)) if k == "code" else t) for k, t in cells]


def teacher_cells(cells):
    return [(k, _interactive_backend(render(t, True)) if k == "code" else t) for k, t in cells]


def count_blanks(cells):
    return sum(len(BLANK.findall(t)) for k, t in cells if k == "code")


def load_cells(path):
    """Read a built notebook back into ("md"|"code", source) pairs."""
    nb = nbformat.read(path, as_version=4)
    return [("md" if c.cell_type == "markdown" else "code", c.source) for c in nb.cells]
