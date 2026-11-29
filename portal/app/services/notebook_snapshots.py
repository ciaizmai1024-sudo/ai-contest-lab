"""Safe teacher-only access to immutable notebook grading snapshots."""
import re
from pathlib import Path,PurePosixPath

SAFE_REL=re.compile(r"^[0-9]+/[a-z0-9][a-z0-9-]{1,95}/[0-9a-f]{64}-[0-9a-f]{16}\.ipynb$")

def resolve_snapshot(root:str|Path,relative_path:str):
    if not SAFE_REL.fullmatch(relative_path or ""):return None
    base=Path(root).resolve();target=base.joinpath(*PurePosixPath(relative_path).parts)
    try:
        if target.is_symlink():return None
        resolved=target.resolve(strict=True)
        if base not in resolved.parents or not resolved.is_file():return None
        return resolved
    except OSError:return None
