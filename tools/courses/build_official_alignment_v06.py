#!/usr/bin/env python3
"""Build unpublished, versioned official-sample alignment drafts; never writes curriculum/.
Initial P0 slice: Day19 exact image-prediction API.
"""
from __future__ import annotations
import copy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools/courses'))
from nbkit import build as write_notebook,student_cells,teacher_cells,count_blanks
from tools.courses import day19_pytorch_predict as day19
STAGE=ROOT/'staging/v06/official-sample-alignment'


def build(stage_root=STAGE):
    stage_root=Path(stage_root)
    if stage_root.exists():raise FileExistsError(f'refusing to overwrite {stage_root}')
    rid='day19-pytorch-predict-v2';day=copy.deepcopy(day19.DAY);day['id']=rid
    rel=stage_root/'curriculum/releases'/rid;teacher=stage_root/'teacher_resources'/rid
    rel.mkdir(parents=True);teacher.mkdir(parents=True)
    meta=lambda ver:{'release':rid,'version':ver,'day':19,'module':'module2'}
    write_notebook(rel/'01_知识点讲解.ipynb',student_cells(day['lesson']),meta('student'))
    write_notebook(teacher/'02_教师演示.ipynb',teacher_cells(day['lesson']+day.get('demo_extra',[])),meta('teacher'))
    pairs=[]
    answer_names={'03_函数名填空':'03_函数名填空答案','04_参数填空':'04_参数填空答案','05_完整代码补全':'05_完整代码补全答案','06_错误修复':'06_错误修复答案','07_独立实训':'07_独立实训参考答案','08_限时测试':'08_测试参考答案'}
    for name,cells in day['exercises'].items():
        write_notebook(rel/(name+'.ipynb'),student_cells(cells),meta('student'))
        answer=answer_names[name]
        write_notebook(teacher/(answer+'.ipynb'),teacher_cells(cells),meta('teacher'))
        pairs.append({'student':name+'.ipynb','teacher':answer+'.ipynb','blanks':count_blanks(cells)})
    bugs,fixed=day['bugfix']
    write_notebook(rel/'06_错误修复.ipynb',student_cells(bugs),meta('student'))
    write_notebook(teacher/'06_错误修复答案.ipynb',teacher_cells(fixed),meta('teacher'))
    (rel/'README.md').write_text(day['readme'],encoding='utf-8')
    (stage_root/'tools/courses/gates').mkdir(parents=True,exist_ok=True)
    gate={'release_id':rid,'pairs':pairs,'bugfix':{'student':'06_错误修复.ipynb','teacher':'06_错误修复答案.ipynb'},'runnable':['01_知识点讲解.ipynb'],'teacher_runnable':['02_教师演示.ipynb']}
    (stage_root/'tools/courses/gates'/f'{rid}.json').write_text(json.dumps(gate,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage_root/'teacher_resources'/rid/'README.md').write_text('仅供教师审阅；V2未发布，评分rubric待审核。\n',encoding='utf-8')
    old_manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
    old=next(r for r in old_manifest['releases'] if r['release_id']=='day19-pytorch-predict')
    entry={k:v for k,v in old.items() if k not in {'release_id','version','title','description','destination','notebooks','checksum','published','quality_gates'}}
    entry.update(release_id=rid,version='2',title='Day19官方单图预测接口V2',description='依据学生组样题PDF步骤13–14修订：函数仅接image_path/model并返回类别索引。',destination='官方样题专项训练V2/学生组/Day19',notebooks=sorted(p.name for p in rel.glob('*.ipynb')),checksum=None,published=False,quality_gates=[{'result':'NOT RUN','reason':'staging only; full official coverage and student review pending'}])
    sys.path.insert(0,str(ROOT/'shared'));import course_manifest
    entry['checksum']=course_manifest.tree_checksum(str(rel))
    curriculum=stage_root/'curriculum';curriculum.mkdir(parents=True,exist_ok=True)
    (curriculum/'manifest.json').write_text(json.dumps({'version':1,'releases':[entry]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage_root/'README.md').write_text('''# 官方样题对齐 V2（staging only）

此bundle按官方PDF增量生成，附加builder依次包括Day19接口修复、interactive-backend覆盖、Day09双流程和Day05 40题草稿。检查`curriculum/manifest.json`：所有草稿均`published=false`。

不会覆盖旧release或学生Notebook。教师审核、参考答案/等价答案、四学生练习与发布质量门仍未完成。
''',encoding='utf-8')
    return entry,gate

if __name__=='__main__':
    entry,gate=build();print('STAGED NOT PUBLISHED',entry['release_id'],entry['checksum']['value'][:12])
