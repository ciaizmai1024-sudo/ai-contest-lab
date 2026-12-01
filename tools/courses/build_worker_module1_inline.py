#!/usr/bin/env python3
"""Create an additive inline-rendering revision of the worker Module-1 lesson."""
from __future__ import annotations
import hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'shared'))
from course_manifest import tree_checksum
SRC_ID='worker-module1-text-preprocess-v1'
RID='worker-module1-text-preprocess-v2-inline'
MANIFEST=ROOT/'curriculum/manifest.json'
RELEASES=ROOT/'curriculum/releases'
FILENAME='01_职工组模块一训练.ipynb'

def build():
    src=RELEASES/SRC_ID; dst=RELEASES/RID
    dst.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src/FILENAME,dst/FILENAME)
    path=dst/FILENAME; nb=json.loads(path.read_text(encoding='utf-8'))
    chart=None
    for cell in nb['cells']:
        if cell.get('cell_type')!='code':continue
        source=cell.get('source',[]); text=''.join(source) if isinstance(source,list) else source
        if "fig, axes = plt.subplots(2, 2, figsize=(14, 10))" in text:
            chart=cell
            old="import matplotlib.pyplot as plt\nfig, axes = plt.subplots(2, 2, figsize=(14, 10))"
            new='''import os
import matplotlib
# Interactive Jupyter uses inline; explicit headless tests can preserve Agg.
if os.environ.get("AI_CONTEST_HEADLESS_TEST") != "1":
    from IPython import get_ipython
    _ip = get_ipython()
    if _ip is not None:
        _ip.run_line_magic("matplotlib", "inline")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 2, figsize=(14, 10))'''
            if old not in text:raise SystemExit('chart-cell import pattern changed')
            text=text.replace(old,new,1)
            text=text.replace('plt.tight_layout()\n','plt.tight_layout()\nplt.show()  # 显式提交图像到Notebook输出\n',1)
            cell['source']=text.splitlines(keepends=True) if isinstance(source,list) else text
    if chart is None:raise SystemExit('worker module-1 chart cell not found')
    first=nb['cells'][0]
    source=first.get('source',[]); text=''.join(source) if isinstance(source,list) else source
    text=text.replace('# 职工组模块一：通信文本预处理','# 职工组模块一：通信文本预处理 V2 inline',1)
    text+='\n\n> V2修复：绘图单元在导入`pyplot`前显式启用IPython inline，并调用`plt.show()`提交PNG输出。'
    first['source']=text.splitlines(keepends=True) if isinstance(source,list) else text
    path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    data=json.loads(MANIFEST.read_text(encoding='utf-8'))
    old=next(e for e in data['releases'] if e['release_id']==SRC_ID)
    entry={k:v for k,v in old.items() if k not in ('checksum','published','quality_gates','approval_note','release_id','version','title','description','destination','notebooks')}
    entry.update({'release_id':RID,'version':'2','title':'职工组模块一：通信文本预处理 V2 inline',
      'description':'修复Notebook Matplotlib绘图输出：交互Kernel显式inline并plt.show；保留v1 release和学生文件。',
      'destination':'职工组训练/模块一_文本预处理_V2_inline','notebooks':[FILENAME],
      'groups':['worker'],'published':False,
      'quality_gates':[{'result':'UNVERIFIED','reason':'inline图像MIME执行验证通过；实际职工账号JupyterLab浏览器验收未完成。'}],
      'approval_note':'Add-only worker course rendering fix; old v1 release and personal files are retained.'})
    entry['checksum']=tree_checksum(str(dst))
    if any(e['release_id']==RID for e in data['releases']):
        raise SystemExit(f'{RID} already exists; do not overwrite a published release')
    data['releases'].append(entry)
    MANIFEST.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'created {RID} published=false checksum={entry["checksum"]["value"]}')

if __name__=='__main__':build()
