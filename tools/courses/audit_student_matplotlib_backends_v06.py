#!/usr/bin/env python3
"""Read-only inventory of explicit non-interactive Matplotlib backends in published student notebooks."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
rows=[]
for release in manifest['releases']:
    if not release.get('published'):continue
    base=ROOT/'curriculum/releases'/release['release_id']
    for p in sorted(base.rglob('*.ipynb')):
        try:nb=json.loads(p.read_text(encoding='utf-8'))
        except Exception:continue
        for i,c in enumerate(nb.get('cells',[])):
            if c.get('cell_type')!='code':continue
            src=''.join(c.get('source',[])) if isinstance(c.get('source'),list) else c.get('source','')
            if re.search(r"matplotlib\.use\(\s*['\"](?:Agg|agg)['\"]",src):
                rows.append({'release_id':release['release_id'],'notebook':p.relative_to(base).as_posix(),
                    'cell_id':c.get('id'),'cell_index':i,'match':'matplotlib.use(Agg)'})
print(json.dumps({'scope':'published student release notebooks only','count':len(rows),'matches':rows},ensure_ascii=False,indent=2))
