#!/usr/bin/env python3
"""Create an add-only inline rendering overlay for the student official visualization workbook."""
from __future__ import annotations
import hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'shared'))
from course_manifest import tree_checksum
SRC='module1-official-visualization-v2'
RID='module1-official-visualization-v2-inline'
RELEASES=ROOT/'curriculum/releases'; MANIFEST=ROOT/'curriculum/manifest.json'
FILENAME='01_官方图表考点专项.ipynb'

def build():
    src=RELEASES/SRC; dst=RELEASES/RID
    if dst.exists():raise SystemExit('overlay exists; refusing to overwrite')
    shutil.copytree(src,dst)
    path=dst/FILENAME; nb=json.loads(path.read_text(encoding='utf-8'))
    nb['metadata']['release']='module1-official-visualization-v2-inline'
    intro=nb['cells'][0]
    source=intro.get('source',[]); text=''.join(source) if isinstance(source,list) else source
    text += '\n\n> V2 inline显示版：运行后端初始化单元后再完成图表空白。每个绘图题可在代码末尾调用`plt.show()`；旧release和个人目录不覆盖。'
    intro['source']=text.splitlines(keepends=True) if isinstance(source,list) else text
    setup={
      'cell_type':'code','id':'worker-inline-setup','metadata':{},'execution_count':None,'outputs':[],
      'source':'''import os
import matplotlib
if os.environ.get("AI_CONTEST_HEADLESS_TEST") != "1":
    from IPython import get_ipython
    _ip = get_ipython()
    if _ip is not None:
        _ip.run_line_magic("matplotlib", "inline")
import matplotlib.pyplot as plt
import seaborn as sns
print("Matplotlib backend:", matplotlib.get_backend())
'''.splitlines(keepends=True)}
    smoke_md={'cell_type':'markdown','id':'worker-inline-smoke-md','metadata':{},'source':'## Inline输出快速确认\n\n下面是非考点的教学折线图，仅检查输出通道；官方考点仍从下一题开始。\n'.splitlines(keepends=True)}
    smoke_code={'cell_type':'code','id':'worker-inline-smoke','metadata':{},'execution_count':None,'outputs':[],
      'source':'fig, ax = plt.subplots(figsize=(4, 2))\nax.plot([0, 1], [0, 1])\nax.set_title("inline output check")\nplt.tight_layout()\nplt.show()\nplt.close(fig)\n'.splitlines(keepends=True)}
    nb['cells'][1:1]=[setup,smoke_md,smoke_code]
    for i,c in enumerate(nb['cells']):
      if not c.get('id'):c['id']=hashlib.sha1(f'{i}:{"".join(c.get("source",[]))}'.encode()).hexdigest()[:8]
    path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    data=json.loads(MANIFEST.read_text(encoding='utf-8'))
    original=next(e for e in data['releases'] if e['release_id']==SRC)
    entry={k:v for k,v in original.items() if k not in {'release_id','title','description','version','destination','notebooks','checksum','published','quality_gates','approval_note'}}
    entry.update({'release_id':RID,'module':'module1','day':6,'title':'学生组官方Matplotlib/Seaborn任务V2 inline',
      'description':'学生组官方图表考点练习的inline显示版；旧release和个人文件保留。','version':'2-inline',
      'destination':'官方样题专项训练V2/学生组/Day06-Day07_inline','notebooks':[FILENAME],
      'groups':['student'],'published':False,
      'quality_gates':[{'result':'UNVERIFIED','reason':'Inline backend and PNG MIME verified; official task solutions/grader and actual student browser verification not completed.'}],
      'approval_note':'Add-only inline rendering overlay; original release/home files retained.'})
    entry['checksum']=tree_checksum(str(dst))
    data['releases'].append(entry)
    MANIFEST.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'created {RID} published=false checksum={entry["checksum"]["value"]}')

if __name__=='__main__':build()
