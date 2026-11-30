#!/usr/bin/env python3
"""Add unscaffolded independent-programming notebooks to staged Module 1 V2 drafts.
No published release, answer key, student file, or production manifest is modified.
"""
from __future__ import annotations
import hashlib
import json
import shutil
import sys
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.courses.module1_v06_supplements import SUPPLEMENTS
STAGE=ROOT/'staging/v06/module1-autonomy-v2'
COURSE_SOURCES={
 'day01-numpy-v1':ROOT/'staging/v06/module1-clarity/day01-numpy-v2',
 'day02-pandas-v1':ROOT/'staging/v06/module1-prompt-revisions-r2/curriculum/releases/day02-pandas-v1-v2',
 'day03-data-cleaning':ROOT/'staging/v06/module1-prompt-revisions-r2/curriculum/releases/day03-data-cleaning-v2',
 'day04-boolean-iqr':ROOT/'staging/v06/module1-prompt-revisions-r2/curriculum/releases/day04-boolean-iqr-v2',
 'day05-feature-engineering':ROOT/'staging/v06/module1-clarity/day05-feature-engineering-v2',
 'day06-matplotlib':ROOT/'staging/v06/module1-prompt-revisions-r2/curriculum/releases/day06-matplotlib-v2',
 'day07-seaborn':ROOT/'staging/v06/module1-prompt-revisions-r2/curriculum/releases/day07-seaborn-v2',
 'day08-sklearn':ROOT/'staging/v06/module1-prompt-revisions-r2/curriculum/releases/day08-sklearn-v2',
 'day09-module1-mock':ROOT/'staging/v06/module1-v2/curriculum/releases/day09-module1-mock-v2',
}
TASKS={
'day01-numpy-v1':('NumPy班级成绩独立分析','data/day01_scores.csv',"""自行设计程序完成：读取首行为列名的CSV（不要把表头当数据，空成绩按NaN处理）；报告数组shape和每列NaN数量；计算忽略缺失的列均值；筛选数学分数≥80的行；输出数学成绩从高到低的数据行号（从0计），NaN放最后。说明为什么不可把缺失直接当0求均值。"""),
'day02-pandas-v1':('学生成绩表独立探索','data/day02_students.csv',"""自行设计程序完成：用Pandas读取CSV；打印行列数、列名和前几行；检查各列类型；选择一个数值列，用describe输出统计摘要；把探索结果写成自己的Markdown结论。只用本日已讲的读取/查看功能，不要求groupby或建模。"""),
'day03-data-cleaning':('电信数据清洗小任务','data/day03_telco.csv',"""自行清洗电信客户表：统计原始缺失和重复customerID；把MonthlyCharges中的“未知”转成缺失再转为数值；删除重复customerID但保留第一次；用MonthlyCharges中位数填补缺失。输出清洗前后行数、填补前后缺失数和平均月费；确保Churn仍是标签列且不把它填进数值特征。不要覆盖输入CSV。"""),
'day04-boolean-iqr':('电信月费异常值诊断','data/day04_telco_subset.csv',"""自行分析MonthlyCharges：计算Q1、Q3、IQR及上下界(Q1−1.5×IQR, Q3+1.5×IQR)；同时应用下界和上界筛选正常记录；列出被剔除记录的customerID与月费，并报告高端/低端异常各有多少。不要只筛高端，也不要把Churn当作异常值条件。"""),
'day05-feature-engineering':('客户特征工程独立任务','data/day05_customers.csv',"""自行读取客户表，按tenure派生tenure_group（<12月为新客、12到不足24月为成长、≥24月为稳定）；把Contract映射成中文标签；新增is_long_term布尔列（tenure≥24）。最后按tenure_group汇总人数和平均MonthlyCharges，并解释这些特征可以支持什么分析。边界值12、24必须各自归入且只归入一个区间。"""),
'day06-matplotlib':('班级成绩图表独立任务','data/day06_scores.csv',"""自行读入班级成绩表并制作小型图表页：按class汇总math平均分并画柱状图；画math与english的散点图；画english分数直方图。每幅图写清标题、轴标签和单位，类别图按平均分排序；将完整图保存到outputs/day06_dashboard.png（目录不存在先创建）。不得只调用整段现成绘图代码。"""),
'day07-seaborn':('班级成绩分布可视化','data/day07_scores.csv',"""自行用Seaborn分析不同班级的成绩：用boxplot比较math分布；用histplot查看english分布并按class着色；另做class人数计数图。标题/坐标/单位标清，图例含义准确；只描述图中分布，不据此声称班级造成分数差异。"""),
'day08-sklearn':('客户流失分类独立建模','data/day08_customers.csv',"""自行搭建完整小流程：用Churn生成0/1标签；以tenure、MonthlyCharges和Contract One-Hot列为X；先按test_size=0.25、random_state=42、stratify=y划分训练/测试集，再只在训练集fit StandardScaler；训练随机森林、预测测试集、报告accuracy与标签顺序[0,1]对应的2×2混淆矩阵。确认X不含Churn或任何目标副本。数据为合成样例，不能声称真实业务准确率。"""),
'day09-module1-mock':('模块一独立综合编程','data/day09_customers.csv',"""从空白程序开始完成样题核心分析：读取、清理TotalCharges、删除无用列、IQR处理、至少派生两个特征、可视化一个业务关系、构造无泄漏的X/y、分层切分、训练随机森林、在测试集评估并保存一份CSV报告。每一步自己命名变量并打印关键shape；不提供完整框架。数据合成，不代表现实模型性能。"""),
}


def cell_id(rid,text):return hashlib.sha256((rid+'\0independent\0'+text).encode()).hexdigest()[:8]

def make_notebook(rid,title,dataset,task):
    instructions=f"""# 09 独立编程｜{title}

**这是无代码骨架的独立任务**：只提供背景、输入文件、交付要求和运行环境；请自行导入模块、定义变量、组织数据处理和输出。数据文件：`{dataset}`。

## 任务
{task}

## 提交前自查
- 能从干净内核按顺序运行；不依赖旧输出或Notebook隐藏状态。
- 输出对应题意，解释主要变量/shape；错误输入要给出清楚提示。
- 不修改随课程下发的原始数据文件，不把合成样例结论说成真实模型能力。

当前为V2教学草稿，未配置自动评分；运行成功不等于系统判定通过。请保存后由教师/学生按清单人工复核。"""
    return {'cells':[{'cell_type':'markdown','id':cell_id(rid,instructions),'metadata':{},'source':instructions},
                     {'cell_type':'code','id':cell_id(rid,'answer-area'),'metadata':{},'execution_count':None,'outputs':[],'source':''}],
            'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},
                        'ai_contest':{'release':rid,'version':'v06-preview','assessment':'ungraded-independent-draft'}},
            'nbformat':4,'nbformat_minor':5}


def build(stage_root=STAGE):
    stage_root=Path(stage_root)
    if stage_root.exists():raise FileExistsError(f'refusing to overwrite stage tree: {stage_root}')
    curriculum=stage_root/'curriculum';releases=curriculum/'releases'
    old_manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
    old={r['release_id']:r for r in old_manifest['releases'] if r.get('published')}
    entries=[];mapping={}
    try:
        for old_id,source in COURSE_SOURCES.items():
            if not source.is_dir():raise FileNotFoundError(source)
            new_id=old_id+'-v2';target=releases/new_id;shutil.copytree(source,target)
            if old_id in SUPPLEMENTS:
                lesson=target/'01_知识点讲解.ipynb'
                if not lesson.exists():raise FileNotFoundError(f'lesson missing: {lesson}')
                nb=json.loads(lesson.read_text(encoding='utf-8'))
                for kind,text in SUPPLEMENTS[old_id]:
                    cell={'cell_type':'markdown' if kind=='md' else 'code',
                          'id':cell_id(new_id,text),'metadata':{'v06_supplement':True},
                          'source':text if kind=='md' else text,
                          **({'execution_count':None,'outputs':[]} if kind=='code' else {})}
                    nb['cells'].append(cell)
                lesson.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            if old_id!='day09-module1-mock':
                nb=make_notebook(new_id,*TASKS[old_id])
                (target/'09_独立编程.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            else:
                existing=json.loads((target/'09_独立编程.ipynb').read_text(encoding='utf-8'))
                # Preserve the already staged no-skeleton Day09 task; ensure its draft status is explicit.
                existing['metadata'].setdefault('ai_contest',{})['assessment']='ungraded-independent-draft'
                (target/'09_独立编程.ipynb').write_text(json.dumps(existing,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            route=f"# {old[old_id]['title']} V2学习路线\n\n旧release `{old_id}`继续保留。完成旧分层练习后，使用新增的09独立编程任务迁移知识点。当前未自动评分。\n"
            (target/'00_今日学习路线.md').write_text(route,encoding='utf-8')
            summary=f"# {old[old_id]['title']} V2知识点总结\n\n本版本附无代码骨架独立编程任务；能力点映射及教师评分标准尚待审核。\n"
            (target/'12_今日知识点总结.md').write_text(summary,encoding='utf-8')
            (target/'V06_修订说明.md').write_text('V2 staging：保留旧Notebook，新增09无骨架独立任务；未发布、无自动评分。\n',encoding='utf-8')
            for p in target.glob('*.ipynb'):
                notebook=json.loads(p.read_text(encoding='utf-8'))
                notebook.setdefault('metadata',{}).setdefault('ai_contest',{}).update(release=new_id,version='v06-preview')
                p.write_text(json.dumps(notebook,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            entry={k:v for k,v in old[old_id].items() if k not in ('release_id','checksum','quality_gates','published','destination','notebooks','datasets','version','title','description')}
            entry.update(release_id=new_id,module=old[old_id]['module'],day=old[old_id]['day'],
                title=old[old_id]['title']+' V2',description='版本化独立编程补充草稿；未评分。',version='2',
                destination='模块一专项训练V2/'+old_id,notebooks=sorted(p.name for p in target.glob('*.ipynb')),
                datasets=old[old_id].get('datasets',[]),estimated_minutes=old[old_id].get('estimated_minutes',0),
                difficulty=old[old_id].get('difficulty','入门'),checksum=None,
                quality_gates=[{'result':'NOT RUN','reason':'draft; independent-programming task awaits teacher review'}],published=False)
            entries.append(entry);mapping[old_id]={'new_release_id':new_id,'status':'staging-only, published=false'}
        import sys
        sys.path.insert(0,str(ROOT/'shared'));import course_manifest
        for entry in entries:entry['checksum']=course_manifest.tree_checksum(str(releases/entry['release_id']))
        curriculum.mkdir(parents=True,exist_ok=True)
        (curriculum/'manifest.json').write_text(json.dumps({'version':1,'releases':entries},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (stage_root/'legacy_course_id_map.json').write_text(json.dumps({'status':'staging-only; old releases remain active',
            'mapping':mapping},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (stage_root/'README.md').write_text('''# Module 1 V2 autonomy drafts

Nine Day01–Day09 releases add an unscaffolded independent-programming notebook. All entries are `published=false`; scoring rubrics, reference solutions, and teacher approval are NOT RUN. Do not publish from this staging bundle without review and authorization.
''',encoding='utf-8')
        return entries
    except Exception:
        shutil.rmtree(stage_root,ignore_errors=True)
        raise

if __name__=='__main__':
    for e in build():print('STAGED NOT PUBLISHED',e['release_id'],e['checksum']['value'][:12])
