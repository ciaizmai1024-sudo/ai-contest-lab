"""Shared helpers for building course notebooks.
Markup in code cells: text inside ⟦ ⟧ is ONE blank answer. Teacher version keeps the answer,
student version shows ____. Keep at most one blank per line so both versions line up."""
import os
import re
import uuid

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

BLANK = re.compile(r"⟦(.*?)⟧")


def render(src, teacher):
    if teacher:
        return BLANK.sub(r"\1", src)
    out = []
    for line in src.split("\n"):
        assert len(BLANK.findall(line)) <= 1, f"more than one blank on a line: {line}"
        out.append(BLANK.sub("____", line))
    return "\n".join(out)


def build(path, cells, meta):
    """cells: list of ("md", text) or ("code", text). Code markup is rendered per version."""
    nb_cells = []
    for kind, text in cells:
        assert "⟦" not in text and "⟧" not in text, f"unrendered blank markup in {path}: {text[:80]}"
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


def student_cells(cells):
    return [(k, render(t, False) if k == "code" else t) for k, t in cells]


def teacher_cells(cells):
    return [(k, render(t, True) if k == "code" else t) for k, t in cells]


def count_blanks(cells):
    return sum(len(BLANK.findall(t)) for k, t in cells if k == "code")
