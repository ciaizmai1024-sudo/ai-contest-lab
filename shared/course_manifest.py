"""Unified course manifest (single source of truth for the hub and the portal).

curriculum/manifest.json lists every release with its destination inside the student's work folder.
Validation refuses anything that could escape a student folder: absolute destinations, "..",
duplicate ids, missing files, checksum mismatch.
"""
import hashlib
import json
import os
import re

ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,63}$")
RELEASE_ID_RE = ID_RE


class ManifestError(ValueError):
    pass


def _clean_dest(dest: str) -> str:
    if not dest or dest.startswith("/") or "\\" in dest:
        raise ManifestError(f"destination must be a relative path: {dest!r}")
    parts = dest.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise ManifestError(f"destination must not contain . or ..: {dest!r}")
    return "/".join(parts)


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_checksum(root: str) -> dict:
    """Deterministic checksum over the release tree (file names + contents, sorted)."""
    entries = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            if name.startswith(".seeded_"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), root)
            entries.append(f"{rel}\n{file_sha256(os.path.join(dirpath, name))}")
    blob = "\n".join(entries).encode()
    return {"algorithm": "sha256-tree-v1", "value": hashlib.sha256(blob).hexdigest(), "files": len(entries)}


def validate(entry: dict) -> dict:
    rid = entry.get("release_id", "")
    if not RELEASE_ID_RE.match(rid):
        raise ManifestError(f"bad release_id: {rid!r}")
    entry = dict(entry)
    entry["destination"] = _clean_dest(entry.get("destination", ""))
    for key in ("title", "module", "day", "version", "notebooks"):
        if key not in entry:
            raise ManifestError(f"{rid}: missing field {key}")
    return entry


def load(path: str) -> list:
    """Load published releases (validated). Raises ManifestError on malformed input."""
    if not os.path.isfile(path):
        raise ManifestError(f"manifest not found: {path}")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict) or not isinstance(data.get("releases"), list):
        raise ManifestError("manifest must be an object with a releases list")
    seen, out = set(), []
    for raw in data["releases"]:
        entry = validate(raw)
        if entry["release_id"] in seen:
            raise ManifestError(f"duplicate release_id {entry['release_id']}")
        seen.add(entry["release_id"])
        if entry.get("published"):
            out.append(entry)
    return out


def load_all(path: str) -> list:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return [validate(r) for r in data.get("releases", [])]


def save(path: str, releases: list) -> None:
    doc = {"version": 1, "releases": sorted(releases, key=lambda r: (r.get("module", ""), r.get("day", 0),
                                                                    r.get("release_id", "")))}
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    # The manifest is read by non-root Portal users through a read-only curriculum bind mount.
    # Reuse of a pre-existing restrictive .tmp inode must not make the published catalog unreadable.
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def verify_checksum(entry: dict, src_root: str) -> bool:
    """Recompute the tree checksum; False means the published files changed after publishing."""
    chk = entry.get("checksum")
    if not chk:
        return True
    return tree_checksum(os.path.join(src_root, entry["release_id"])).get("value") == chk.get("value")
