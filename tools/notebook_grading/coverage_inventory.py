#!/usr/bin/env python3
"""Inventory published Notebook entries and declared grading support, without executing code.

This is an audit, not a declaration that a rubric is correct or reviewed. Run from any directory:
    python tools/notebook_grading/coverage_inventory.py [--json]
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]


def inventory(manifest: dict, registry: dict, releases_root: Path) -> list[dict]:
    registered = {}
    for definition in registry.get('notebooks', []):
        key = (definition['release_id'], definition['relative_path'])
        if key in registered:
            raise ValueError(f'duplicate grading entry: {key}')
        registered[key] = definition
    rows = []
    seen = set()
    for release in manifest['releases']:
        if not release.get('published'):
            continue
        rid = release['release_id']
        if not rid or Path(rid).name != rid or rid in ('.', '..') or '\\' in rid:
            raise ValueError(f'unsafe release id: {rid!r}')
        for name in release['notebooks']:
            path = PurePosixPath(name)
            if path.is_absolute() or not path.parts or any(p in ('.', '..') for p in path.parts) or '\\' in name:
                raise ValueError(f'unsafe notebook path: {name!r}')
            key = (rid, name)
            if key in seen:
                raise ValueError(f'duplicate published notebook: {key}')
            seen.add(key)
            definition = registered.get(key)
            file = releases_root / rid
            safe = True
            for part in path.parts:
                file = file / part
                if file.is_symlink():
                    safe = False
                    break
            try:
                file.resolve(strict=False).relative_to(releases_root.resolve())
            except ValueError:
                safe = False
            exists = safe and file.is_file()
            actual_hash = hashlib.sha256(file.read_bytes()).hexdigest() if exists else None
            expected_hash = definition.get('template_sha256') if definition else None
            rows.append({'release_id': rid, 'notebook': name, 'exists': exists,
                         'registered': definition is not None,
                         'template_hash_matches': actual_hash == expected_hash if definition else None,
                         'graders': sorted({q.get('grader', '') for q in definition.get('questions', [])}) if definition else [],
                         'execution_grading_verified': False})
    extra = set(registered) - seen
    if extra:
        raise ValueError(f'grading entries absent from published manifest: {sorted(extra)}')
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='emit per-notebook JSON')
    args = parser.parse_args()
    manifest = json.loads((ROOT / 'curriculum/manifest.json').read_text(encoding='utf-8'))
    registry = json.loads((ROOT / 'curriculum/grading/notebooks.json').read_text(encoding='utf-8'))
    rows = inventory(manifest, registry, ROOT / 'curriculum/releases')
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    print(f'published notebook entries: {len(rows)}')
    print(f'registered AST/other rubric entries: {sum(r["registered"] for r in rows)}')
    print(f'unregistered entries: {sum(not r["registered"] for r in rows)}')
    print(f'missing or symlink entries: {sum(not r["exists"] for r in rows)}')
    print(f'registered template hash mismatches: {sum(r["registered"] and not r["template_hash_matches"] for r in rows)}')
    print('execution grading verified: 0 (not implemented)')


if __name__ == '__main__':
    main()
