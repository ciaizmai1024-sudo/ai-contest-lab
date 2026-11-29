"""Catalog-backed student library. Only explicitly catalogued student assets are addressable."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path, PurePosixPath

ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")


class MaterialLibraryError(ValueError):
    pass


def load_catalog(catalog_path: str | Path) -> dict:
    try:
        doc = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MaterialLibraryError("material catalog unavailable or invalid") from exc
    if doc.get("version") != 1 or not isinstance(doc.get("materials"), list) or not isinstance(doc.get("notebooks"), list):
        raise MaterialLibraryError("unsupported material catalog schema")
    seen = set()
    for row in doc["materials"] + doc["notebooks"]:
        if not ID.fullmatch(row.get("id", "")) or row["id"] in seen:
            raise MaterialLibraryError("invalid or duplicate material ID")
        seen.add(row["id"])
    for row in doc["materials"]:
        if row.get("kind") != "pdf" or row.get("visibility") != "student":
            raise MaterialLibraryError(f"only student PDF assets belong in library: {row.get('id')}")
    return doc


def asset_path(catalog_path: str | Path, row: dict, kind: str) -> Path | None:
    """Resolve an allow-listed relative file; reject symlinks and any path escape."""
    field = "file"
    rel = row.get(field, "")
    p = PurePosixPath(rel)
    expected = "public" if kind == "pdf" else "notebooks"
    extension = ".pdf" if kind == "pdf" else ".ipynb"
    if p.is_absolute() or ".." in p.parts or not p.parts or p.parts[0] != expected or p.suffix.lower() != extension:
        return None
    root = Path(catalog_path).resolve().parent
    base = root / expected
    target = root.joinpath(*p.parts)
    try:
        resolved = target.resolve(strict=True)
        if base.resolve() not in resolved.parents or target.is_symlink() or not resolved.is_file():
            return None
        return resolved
    except OSError:
        return None


def find_material(catalog: dict, item_id: str) -> dict | None:
    return next((m for m in catalog["materials"] if m["id"] == item_id), None)


def find_notebook(catalog: dict, item_id: str) -> dict | None:
    return next((m for m in catalog["notebooks"] if m["id"] == item_id), None)


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
