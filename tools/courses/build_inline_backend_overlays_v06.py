#!/usr/bin/env python3
"""Create unpublished inline-backend copies of all published student notebooks with Agg calls."""
import json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'staging/v06/official-sample-alignment'
SOURCES={
 'day06-matplotlib':ROOT/'curriculum/releases/day06-matplotlib',
 'day07-seaborn':ROOT/'curriculum/releases/day07-seaborn',
 'day08-sklearn':ROOT/'curriculum/releases/day08-sklearn',
 'day09-module1-mock':ROOT/'staging/v06/module1-autonomy-v2/curriculum/releases/day09-module1-mock-v2',
 'day10-opencv-basics':ROOT/'curriculum/releases/day10-opencv-basics',
 'day11-opencv-morphology':ROOT/'curriculum/releases/day11-opencv-morphology',
 'day12-opencv-contours-template':ROOT/'curriculum/releases/day12-opencv-contours-template',
 'day13-opencv-card-digits':ROOT/'curriculum/releases/day13-opencv-card-digits',
 'day15-pytorch-dataset':ROOT/'curriculum/releases/day15-pytorch-dataset',
 'sample-student-m1-v1':ROOT/'curriculum/releases/sample-student-m1-v1',
 'sample-student-m3-v1':ROOT/'curriculum/releases/sample-student-m3-v1',
}
INLINE='if os.environ.get("AI_CONTEST_HEADLESS_TEST") != "1":\n    from IPython import get_ipython\n    _ip=get_ipython()\n    if _ip is not None: _ip.run_line_magic("matplotlib", "inline")'

def build(stage_root=STAGE):
    stage_root=Path(stage_root);manifest_path=stage_root/'curriculum/manifest.json'
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    current={r['release_id'] for r in manifest['releases']}
    root_manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
    old={r['release_id']:r for r in root_manifest['releases'] if r.get('published')}
    sys.path.insert(0,str(ROOT/'shared'));import course_manifest
    created=[]
    for old_id,source in SOURCES.items():
        new_id=old_id+'-v2-inline'
        if new_id in current:continue
        target=stage_root/'curriculum/releases'/new_id
        shutil.copytree(source,target)
        changed=0
        for p in target.rglob('*.ipynb'):
            nb=json.loads(p.read_text(encoding='utf-8'))
            for cell in nb.get('cells',[]):
                if cell.get('cell_type')!='code':continue
                src=''.join(cell.get('source',[])) if isinstance(cell.get('source'),list) else cell.get('source','')
                if "matplotlib.use('Agg')" not in src and 'matplotlib.use("Agg")' not in src:continue
                src=src.replace("matplotlib.use('Agg')",INLINE).replace('matplotlib.use("Agg")',INLINE)
                src='import os\n'+src
                cell['source']=src;changed+=1
            nb.setdefault('metadata',{}).setdefault('ai_contest',{})['release']=new_id
            p.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        if changed==0:raise ValueError(f'{old_id}: expected Agg student-cell hits')
        base_id=old_id
        entry={k:v for k,v in old[base_id].items() if k not in {'release_id','version','title','description','destination','notebooks','checksum','published','quality_gates'}}
        entry.update(release_id=new_id,version='2',title=old[base_id]['title']+' V2 inline',description='Staging-only copy: interactive Jupyter inline rendering; headless tests select Agg by env.',destination='官方样题专项训练V2/'+old_id,notebooks=sorted(p.name for p in target.glob('*.ipynb')),checksum=None,published=False,quality_gates=[{'result':'NOT RUN','reason':'inline output staged; browser/teacher/student quality gates pending'}])
        entry['checksum']=course_manifest.tree_checksum(str(target))
        manifest['releases'].append(entry);current.add(new_id);created.append((entry,changed))
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    mapping=stage_root/'backend_v2_map.json'
    mapping.write_text(json.dumps({'status':'published=false; old student releases preserved','overlays':{e['release_id']:{'new_release_id':e['release_id']+'-v2-inline','agg_cells_rewritten':n,'headless_test_env':'MPLBACKEND=Agg AI_CONTEST_HEADLESS_TEST=1'} for e,n in created}},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return created

if __name__=='__main__':
    for e,n in build():print('STAGED NOT PUBLISHED',e['release_id'],f'cells={n}')
