#!/usr/bin/env python3
"""Import the supplied worker-group ZIP as three additive, JupyterHub-relative releases.

The ZIP itself is an input artifact and is not copied to Git. Reference answer sheet and pre-run
outputs remain teacher/local material; published notebooks are cleaned of stale execution output.
"""
from __future__ import annotations
import hashlib, json, shutil, sys, tempfile, zipfile
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'shared'))
from course_manifest import tree_checksum
RELEASES=ROOT/'curriculum/releases'; MANIFEST=ROOT/'curriculum/manifest.json'
SOURCE_IDS={
 'module1':'worker-module1-text-preprocess-v2-inline',
 'module2':'worker-module2-sms-classification-v1',
 'module3':'sample-worker-m3-v1',
}
NEW={
 'module1':('worker-module1-taskbook-bundle-v3-inline','worker-module1-text-preprocess-v2-inline','职工组模块一：任务书Notebook训练包 V3 inline','职工组训练/模块一_任务书综合V3_inline',1),
 'module2':('worker-module2-taskbook-bundle-v2','worker-module2-sms-classification-v1','职工组模块二：任务书Notebook训练包 V2','职工组训练/模块二_任务书综合V2',2),
 'module3':('worker-module3-taskbook-bundle-v2','sample-worker-m3-v1','职工组模块三：任务书Notebook训练包 V2','职工组训练/模块三_任务书综合V2',13),
}
ZIP_NOTEBOOKS={
 'module1':'notebooks/task1_数据处理_NLP.ipynb',
 'module2':'notebooks/task2_模型训练与评估_PyTorch.ipynb',
 'module3':'notebooks/task3_OpenCV_银行卡检测.ipynb',
}
ASSETS={
 'module1':['task1_customer_service.csv','task1_technical_reports.csv','task1_social_media.csv'],
 'module2':['SMSSpamCollection.tsv'],
 'module3':['task3_card_sample.png','task3_digit_template.png'],
}
SAFE_GUIDES=['02_10天学习计划与180分钟模拟安排.md','04_赛前检查清单.md','05_Java到Python迁移提示.md']
ANSWER_SHEET='01_57个考点与参考答案速查.md'

def decode_name(info):
    raw=info.filename
    if info.flag_bits & 0x800:return raw
    try:return raw.encode('cp437').decode('utf-8')
    except UnicodeError:return raw

def extract_safe(archive:Path,dst:Path):
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            name=decode_name(info).replace('\\','/')
            if name.startswith('__MACOSX/') or not name:continue
            parts=PurePosixPath(name).parts
            if name.startswith('/') or any(p in ('','..') for p in parts):raise ValueError(f'unsafe path: {name}')
            out=(dst/Path(*parts)).resolve()
            if dst.resolve() not in out.parents and out!=dst.resolve():raise ValueError(f'path escape: {name}')
            if info.is_dir():out.mkdir(parents=True,exist_ok=True);continue
            out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(z.read(info))

def rel_path(path):return path.relative_to(ROOT).as_posix()

def clean_notebook(src:Path,dst:Path,rid:str,module:str):
    nb=json.loads(src.read_text(encoding='utf-8'))
    for cell in nb.get('cells',[]):
        cell.pop('execution_count',None)
        cell['outputs']=[] if cell.get('cell_type')=='code' else cell.get('outputs',[])
        md=cell.get('metadata',{})
        md.pop('execution',None);md.pop('ExecuteTime',None)
    # Module1 had an author's absolute Mac path; root is now resolved from the JupyterHub work dir.
    if module=='module1':
        for cell in nb['cells']:
            if cell.get('cell_type')!='code':continue
            source=cell.get('source',[]); text=''.join(source) if isinstance(source,list) else source
            text=text.replace('ROOT = Path("/Users/wubin/Downloads/teacher")',
                'cwd = Path.cwd()\nROOT = cwd if (cwd / "assets").exists() else cwd.parent')
            cell['source']=text.splitlines(keepends=True) if isinstance(source,list) else text
    # All three task notebooks explicitly select IPython inline before importing pyplot.
    for cell in nb['cells']:
        if cell.get('cell_type')!='code':continue
        source=cell.get('source',[]); text=''.join(source) if isinstance(source,list) else source
        needle='import matplotlib.pyplot as plt'
        if needle in text:
            setup='''import matplotlib
if os.environ.get("AI_CONTEST_HEADLESS_TEST") != "1":
    from IPython import get_ipython
    _ip = get_ipython()
    if _ip is not None:
        _ip.run_line_magic("matplotlib", "inline")
'''
            if 'import os' not in text.split(needle,1)[0]:setup='import os\n'+setup
            text=text.replace(needle,setup+needle,1)
            cell['source']=text.splitlines(keepends=True) if isinstance(source,list) else text
    nb.setdefault('metadata',{}).setdefault('ai_contest',{}).update(
        release=rid,version='JupyterHub-import',module=module)
    # Stable cell IDs must exist for JupyterLab and grading registries.
    for i,cell in enumerate(nb.get('cells',[])):
        cell.setdefault('id',hashlib.sha1(f'{rid}:{i}'.encode()).hexdigest()[:8])
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')

def copy_common(source:Path,dst:Path):
    pdf=source/'reference/官方职工组样题_原始任务书.pdf'
    if pdf.exists():
        (dst/'reference').mkdir(parents=True,exist_ok=True);shutil.copy2(pdf,dst/'reference/职工组样题.pdf')
    guides=source/'学习资料'
    for name in SAFE_GUIDES:
        src=guides/name
        if src.exists():
            target=dst/'学习资料'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
    screenshot=source/'截图记录模板.docx'
    if screenshot.exists():
        target=dst/'学习资料'/'截图记录模板.docx';target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(screenshot,target)
    (dst/'README.md').write_text('''# 职工组任务书 Notebook 训练包（JupyterHub版）

此课程由用户提供的职工组训练ZIP整理，按各模块分别发布。Notebook与`assets/`位于同一工作目录；代码根据`Path.cwd()`自动定位课程根目录，生成文件写入学生个人工作区的`outputs/`。请从Portal“训练课程”入口打开Notebook，不要搬动assets目录。

这些是按任务书重建的训练Notebook，官方`task1.tar`/`task2.tar`/`task3.tar`仍未提供；数据/图片是训练包随附样例。Notebook源代码保留，原ZIP中预先运行的输出已清除，需要学生自行运行并保存。

为避免把参考答案速查泄漏到学生目录，原包`学习资料/01_57个考点与参考答案速查.md`及`outputs/`预生成结果没有打包。原包其余计划、检查清单、迁移提示和截图模板仅作为辅助材料。没有自动评分，quality gate待教师审核。
''',encoding='utf-8')

def build(archive:Path):
    archive=archive.resolve()
    with tempfile.TemporaryDirectory(prefix='worker-zip-import-') as tmp:
        source=Path(tmp);extract_safe(archive,source)
        # Preserve the teacher-only answer sheet locally; never put it in the student course tree.
        answer=source/'学习资料'/ANSWER_SHEET
        if answer.exists():
            private=ROOT/'teacher_resources/worker-taskbook-zip'
            private.mkdir(parents=True,exist_ok=True)
            target=private/ANSWER_SHEET;shutil.copy2(answer,target);target.chmod(0o600)
        manifest=json.loads(MANIFEST.read_text(encoding='utf-8'));entries=manifest['releases']
        existing={e['release_id'] for e in entries}
        for module,(rid,old_id,title,dest,day) in NEW.items():
            if rid in existing:raise SystemExit(f'refusing to overwrite {rid}')
            target=RELEASES/rid;target.mkdir(parents=True,exist_ok=False)
            old_root=RELEASES/SOURCE_IDS[module]
            # Carry forward the existing tested lesson/sample as a separate notebook in the new bundle.
            if module=='module1':
                shutil.copy2(old_root/'01_职工组模块一训练.ipynb',target/'00_补充文本预处理讲解V2_inline.ipynb')
                old_nb=target/'00_补充文本预处理讲解V2_inline.ipynb'
            elif module=='module2':
                shutil.copy2(old_root/'01_职工组模块二训练.ipynb',target/'00_补充短信分类讲解.ipynb')
                old_nb=target/'00_补充短信分类讲解.ipynb'
            else:
                shutil.copy2(old_root/'00_职工组模块三八个考点讲解.ipynb',target/'00_银行卡检测八考点讲解.ipynb')
                shutil.copy2(old_root/'模块三_银行卡号识别_职工版.ipynb',target/'01_银行卡检测留空练习.ipynb')
                shutil.copytree(old_root/'data',target/'data')
                old_nb=None
            copy_common(source,target)
            assets=target/'assets';assets.mkdir(exist_ok=True)
            for asset in ASSETS[module]:shutil.copy2(source/'assets'/asset,assets/asset)
            course_notebook=target/('task1_职工组任务书训练.ipynb' if module=='module1' else
                                   'task2_职工组任务书训练.ipynb' if module=='module2' else
                                   'task3_职工组任务书完整示例.ipynb')
            clean_notebook(source/ZIP_NOTEBOOKS[module],course_notebook,rid,module)
            if old_nb:
                old=json.loads(old_nb.read_text(encoding='utf-8'));old.setdefault('metadata',{}).setdefault('ai_contest',{})['release']=rid
                old_nb.write_text(json.dumps(old,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            notebooks=sorted(p.name for p in target.glob('*.ipynb'))
            template=next(e for e in entries if e['release_id']==old_id)
            entry={k:v for k,v in template.items() if k not in {'release_id','title','description','version','destination','notebooks','datasets','checksum','published','quality_gates','approval_note'}}
            entry.update({'release_id':rid,'module':module,'day':day,'title':title,
              'description':'用户提供职工组任务书训练ZIP的JupyterHub相对路径整理版；数据为随包教学样例，不是官方task*.tar。',
              'version':rid.rsplit('-v',1)[-1],'destination':dest,'groups':['worker'],'notebooks':notebooks,
              'datasets':sorted(p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file() and p.suffix.lower() in {'.csv','.tsv','.png','.jpg','.jpeg','.txt','.json','.pth','.pt','.pdf','.docx'}),'estimated_minutes':180,'quality_gates':[{'result':'UNVERIFIED','reason':'Path adaptation and notebook execution to be validated; reference answers/official grading not released.'}],
              'published':False,'approval_note':'Add-only import of user-supplied worker taskbook training bundle; no old personal files overwritten.'})
            sys.path.insert(0,str(ROOT/'shared'));from course_manifest import tree_checksum
            entry['checksum']=tree_checksum(str(target));entries.append(entry)
        MANIFEST.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('created unpublished worker taskbook bundles:',[v[0] for v in NEW.values()])

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: import_worker_zip_training.py /path/to/职工组.zip')
    build(Path(sys.argv[1]))
