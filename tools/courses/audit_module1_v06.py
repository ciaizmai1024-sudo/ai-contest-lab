#!/usr/bin/env python3
"""Read-only audit of every published module-one Notebook; never executes student code."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def text(cell):
    source = cell.get('source', '')
    return ''.join(source) if isinstance(source, list) else source


def audit(manifest, root):
    result = []
    for release in manifest['releases']:
        if not release.get('published') or release.get('module') != 'module1':
            continue
        for name in release.get('notebooks', []):
            path = root / release['release_id'] / name
            nb = json.loads(path.read_text(encoding='utf-8'))
            if nb.get('nbformat') != 4 or not isinstance(nb.get('cells'), list):
                raise ValueError(f'invalid notebook: {path}')
            md = [text(c) for c in nb['cells'] if c.get('cell_type') == 'markdown']
            code = [text(c) for c in nb['cells'] if c.get('cell_type') == 'code']
            markers = sum(len(re.findall(r'____', x)) for x in code)
            prompts = [line.strip() for x in code for line in x.splitlines()
                       if re.search(r'#\s*(?:补全\s*)?<\d+>', line)]
            result.append({'release_id': release['release_id'], 'notebook': name,
                           'markdown_cells': len(md), 'code_cells': len(code),
                           'code_blank_markers': markers, 'numbered_prompt_lines': len(prompts),
                           'manual_review_required': True})
    return result


def main():
    manifest = json.loads((ROOT / 'curriculum/manifest.json').read_text(encoding='utf-8'))
    rows = audit(manifest, ROOT / 'curriculum/releases')
    print(json.dumps({'scope': 'published module1, structural audit only',
                      'notebooks': len(rows), 'rows': rows}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
