#!/usr/bin/env python3
"""Build a versioned, unpublished Day09 rewrite in staging; never alter the published release."""
from __future__ import annotations
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OLD_ID='day09-module1-mock'
NEW_ID='day09-module1-mock-v2'
SOURCE=ROOT/'curriculum/releases'/OLD_ID
TARGET=ROOT/'staging/v06/module1-v2/curriculum/releases'/NEW_ID
OLD_TO_NEW={
 '01_知识点讲解.ipynb':'02_知识点详细讲解.ipynb',
 '03_函数名填空.ipynb':'04_函数名专项填空.ipynb',
 '04_参数填空.ipynb':'05_参数专项填空.ipynb',
 '05_完整代码补全.ipynb':'06_完整代码补全.ipynb',
 '06_错误修复.ipynb':'07_错误诊断与修复.ipynb',
 '07_独立实训.ipynb':'08_引导式实训.ipynb',
 '08_限时测试.ipynb':'10_竞赛限时测试.ipynb',
}


ROUTE="""# Day09 V2今日学习路线（未发布草稿）

先复习缺失值清洗、IQR、apply/lambda、One-Hot、train/test split和StandardScaler。再按13个样题步骤理解清洗、特征、可视化和分类流程。

建议顺序：01前置 → 02详细讲解 → 03代码阅读 → 04/05/06专项练习 → 07错误修复 → 08引导实训 → 09独立编程 → 10限时测试 → 12总结。错题强化11需要动态事件/变式系统；本草稿不伪造静态动态文件。

数据是300行合成样例，模型准确率只验证代码流程，不代表真实业务效果。V2按“先切分、训练集fit scaler、测试集transform”纠正旧教程中的数据泄漏，并从特征中排除重复目标标签。"""
SUMMARY="""# Day09 V2今日知识点总结

- 先检查shape/缺失；将文本缺失转为NaN，再安全转数值。
- IQR范围：Q1/Q3、IQR=Q3-Q1、上下界分别Q1-1.5×IQR与Q3+1.5×IQR。
- 用apply/lambda派生列，用map做类别映射；检查结果缺失和类型。
- One-Hot后构建X时删除所有目标衍生列，防止标签泄漏。
- 先划分训练/测试；StandardScaler只对训练数据fit，测试数据只transform。
- 随机森林只在训练集fit；用未参与拟合的测试集score。
- 本课数据为合成数据；准确率不代表现实分类性能。
"""


def cell_text(cell):
    src=cell.get('source','')
    return ''.join(src) if isinstance(src,list) else src


def source_text(cell):
    return cell_text(cell)


def set_text(cell,text):
    cell['source']=text


def make_cell(kind,cell_id,text):
    c={'cell_type':'markdown' if kind=='md' else 'code','id':cell_id,'metadata':{},'source':text}
    if kind=='code':c.update(execution_count=None,outputs=[])
    return c


def stable_id(name,index,text):
    return hashlib.sha256(f'{name}\0{index}\0{text}'.encode()).hexdigest()[:8]


def notebook(name,cells):
    inline_setup='''if os.environ.get("AI_CONTEST_HEADLESS_TEST") != "1":
    from IPython import get_ipython
    _ip=get_ipython()
    if _ip is not None: _ip.run_line_magic("matplotlib", "inline")'''
    prepared=[]
    for kind,text in cells:
        if kind=='code' and ("matplotlib.use('Agg')" in text or 'matplotlib.use("Agg")' in text):
            text=text.replace("matplotlib.use('Agg')",inline_setup).replace('matplotlib.use("Agg")',inline_setup)
            text='import os\n'+text
        prepared.append((kind,text))
    cells=prepared
    out=[make_cell(k,stable_id(name,i,t),t) for i,(k,t) in enumerate(cells)]
    return {'cells':out,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},
        'ai_contest':{'release':NEW_ID,'version':'v06-preview','day':9,'module':'module1'}},
        'nbformat':4,'nbformat_minor':5}


def reading_notebook():
    return notebook('03_代码阅读与输出预测.ipynb',[
      ('md',"""# 03 代码阅读与输出预测

先观察小例子、写下预测，再运行核对。涉及Day05的`apply/lambda`、Day04的布尔筛选和Day02的DataFrame聚合；若前置不熟，先返回对应讲解，不要直接背答案。"""),
      ('md',"""## 题1：逐个元素执行lambda
预测`size`的内容及顺序。注意`apply`在Series上逐个处理值，lambda的条件是`x >= 200`。"""),
      ('code',"""import pandas as pd
amount = pd.Series([199, 200, 260])
size = amount.apply(lambda x: '大额' if x >= 200 else '小额')
print(size.tolist())"""),
      ('md',"""## 题2：按城市汇总
先预测甲、乙两组的总金额。`groupby('city')`按相同城市分组，`['amount'].sum()`对每组求和；结果索引是城市名。"""),
      ('code',"""orders = pd.DataFrame({'city':['甲','乙','甲'], 'amount':[10,5,20]})
print(orders.groupby('city')['amount'].sum().to_dict())"""),
      ('md',"""## 题3：目标列与特征列
如果`ChurnFlag`和`Churn_Yes`都由同一个流失标签生成，二者是否可以同时作为X特征？说明模型可能获得什么不应拥有的信息。"""),
      ('code',''),
    ])


def prereq_notebook():
    return notebook('01_前置知识复习.ipynb',[
      ('md',"""# 01 前置知识复习

本日综合任务需要：Pandas读表/选列/缺失值/One-Hot（Day02–03）、布尔筛选与IQR（Day04）、apply/lambda/map（Day05）、模型划分与标准化（Day08）。先确认自己能读懂目标列、特征列和训练/测试数据。

即使读完仍不懂，也可以跳到对应旧课继续学习；不以此单元当成绩。"""),
      ('code',"""import pandas as pd
small = pd.DataFrame({'label':['否','是','否'], 'amount':[10,20,30]})
small['target'] = small['label'].map({'否':0,'是':1})
X = small.drop(columns=['label','target'])
y = small['target']
print('X形状', X.shape, 'y形状', y.shape)
print('X包含标签吗?', 'target' in X.columns)"""),
      ('md',"""即时检查：为什么X中不能保留`target`？如果先用全部数据fit标准化，再切训练/测试集，会发生什么？下一单元运行后再对照。"""),
      ('code',''),
    ])


def independent_notebook():
    return notebook('09_独立编程.ipynb',[
      ('md',"""# 09 独立编程｜电信客户流失小型分析

**真正独立任务：没有完整程序骨架，也没有`____`填空。** 输入为`data/day09_customers.csv`（本校合成教学数据，300行；不代表真实运营商数据）。自行决定变量、清洗步骤和函数组织。

## 目标

1. 使用Pandas读取CSV，检查行列、字段类型和缺失情况。
2. 把`TotalCharges`中的空串与`NA`当作缺失，转成数值；记录清洗前后行数，并移除无效行和`customerID`。
3. 创建至少两个有业务含义的新特征，例如平均月消费、服务数量、长期合同标记；解释每列规则。
4. 将`Churn`转成0/1标签，One-Hot编码类别特征。构造X时必须移除`Churn`、`ChurnFlag`及其One-Hot目标列，防止标签泄漏。
5. 用`train_test_split(test_size=0.2, random_state=42, stratify=y)`先划分；仅在X_train上fit标准化器，再transform X_test。
6. 训练随机森林并报告测试集准确率；这是合成数据上的流程检查，不是现实流失预测效果。
7. 保存一份结果CSV到`outputs/day09_report.csv`，至少包含清洗行数、特征数、准确率和数据说明；不得覆盖输入CSV。

先把计划写在Markdown，再在下一空白代码cell从头编写。完成条件是代码可复现、没有标签泄漏、结果文件可读且能解释每个指标；本试运行没有自动评分，不会因单次运行成功而记为掌握。"""),
      ('code',''),
      ('md',"""## 自查清单（不提供参考程序）
- [ ] CSV读取路径明确，输入数据未改写
- [ ] 清洗前/后行数和缺失处理规则明确
- [ ] 新特征定义可以用一句话解释
- [ ] X中不含任何形式的目标列
- [ ] 先划分再fit scaler；测试集只transform
- [ ] 结果CSV可用UTF-8重新读取
- [ ] 准确率只描述合成样本，不作真实业务结论"""),
      ('code',''),
    ])


def timed_test():
    cells=[
      ('md',"""# 10 竞赛限时测试｜Day09综合流程（试运行草案）

建议60分钟。数据是300行合成客户表，不代表真实业务性能。每一题写在变量下方；运行全部assert后自行核对输出。此题仍有空位，但不会在当前平台自动评分。遇到不懂API，回到02讲解而不是猜答案。"""),
      ('code',"""import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
FILE='data/day09_customers.csv'
df=pd.read_csv(FILE)
# 1. 输出(行数, 列数)；shape返回二元组
____
# 2. 统计每列缺失数并只显示缺失数大于0的列，存到missing
____
print(missing[missing > 0])"""),
      ('code',"""# 3. TotalCharges中'NA'和空字符串转缺失，再转数值；转换失败按缺失处理
# 赋回df['TotalCharges']
df['TotalCharges'] = ____
# 4. 删除有缺失的行，并删除唯一标识customerID列
# 运行后行数应少于300
df = ____
assert df.shape[0] < 300"""),
      ('code',"""# 5. MonthlyCharges的第一四分位数Q1（25%分位）
Q1 = ____
# 6. MonthlyCharges的第三四分位数Q3（75%分位）
Q3 = ____
# 7. 计算1.5倍IQR上界；下方代码只过滤高端异常值
upper = ____
df = df[df['MonthlyCharges'] <= upper]
assert len(df) > 150"""),
      ('code',"""# 8. 新建AvgCharges=TotalCharges/(tenure+1)，用于避免除零
____
# 9. Month-to-month标0，One year/Two year标1，保存到IsLongTerm
# 结果只允许0和1
df['IsLongTerm'] = ____
assert set(df['IsLongTerm'].unique()) == {0,1}"""),
      ('code',"""# 10. 画InternetService类别与Churn分组计数图，标题说明图意
____
# 11. 生成Contract×Churn的按行归一化交叉表；每行比例和为1
churn_rate = ____
assert (churn_rate.sum(axis=1).round(6) == 1).all()
plt.show()"""),
      ('code',"""# 12. 对df做One-Hot编码，结果enc
enc = ____
# 13. y取Churn_Yes；X必须删除Churn_Yes、Churn_No和重复标签ChurnFlag，避免目标泄漏
y = ____
X = ____
assert not {'Churn_Yes','Churn_No','ChurnFlag'} & set(X.columns)"""),
      ('code',"""# 14. 先划分20%测试集并按y分层，随机种子42
X_train, X_test, y_train, y_test = ____
# 15. 标准化：只在训练集fit；测试集只transform。填写两个完整表达式
scaler = StandardScaler()
X_train_scaled = ____
X_test_scaled = ____
assert len(X_train_scaled) == len(X_train) and len(X_test_scaled) == len(X_test)"""),
      ('code',"""# 16. 用100棵树、随机种子42训练模型
model = RandomForestClassifier(n_estimators=100, random_state=42)
____
# 17. 在独立测试集上算准确率，保存到acc
acc = ____
print('合成测试准确率:', round(acc,3))
assert acc > 0.7"""),
    ]
    return notebook('10_竞赛限时测试.ipynb',cells)


def timed_test():
    return notebook('10_竞赛限时测试.ipynb',[
      ('md',"""# 10 竞赛限时测试｜Day09综合流程（V2草稿）
建议60分钟。数据是300行合成客户表，准确率只用于流程检查。每空前说明目标与边界；无提示答案。该测试暂未配置自动评分，不计成绩。"""),
      ('code',"""import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
FILE='data/day09_customers.csv'
df=pd.read_csv(FILE)
# <1> 输出shape二元组（行数,列数）
____
# <2> 统计每列缺失值并只显示缺失数大于0的列，保存到missing
____
print(missing[missing > 0])"""),
      ('code',"""# <3> TotalCharges中'NA'和空字符串转NaN；用to_numeric，转换失败coerce为NaN
# 将完整处理表达式赋回df['TotalCharges']
df['TotalCharges'] = ____
# <4> 删除含缺失行，并删除customerID列；结果行数应少于300
df = ____
assert df.shape[0] < 300"""),
      ('code',"""# <5> MonthlyCharges第25%分位数
Q1 = ____
# <6> MonthlyCharges第75%分位数
Q3 = ____
# <7> 计算高端IQR上界；下一行只筛除大于上界的行
upper = ____
df = df[df['MonthlyCharges'] <= upper]
assert len(df) > 150"""),
      ('code',"""# <8> 新列AvgCharges=TotalCharges/(tenure+1)，避免除零
____
# <9> Month-to-month映射0，其它合同映射1
# 结果列IsLongTerm的唯一值应为0/1
df['IsLongTerm'] = ____
assert set(df['IsLongTerm'].unique()) == {0,1}"""),
      ('code',"""# <10> 画InternetService类别计数图，并按Churn颜色分组；写标题并显示
____
# <11> 生成Contract×Churn交叉表，按每行归一化，每行和应为1
churn_rate = ____
assert (churn_rate.sum(axis=1).round(6) == 1).all()
plt.show()"""),
      ('code',"""# <12> 对df中类别列做One-Hot，返回enc
enc = ____
# <13> y取Churn_Yes；X删除Churn_Yes/No两列。若自己额外创建ChurnFlag，也必须排除，不能把目标副本当特征
y = ____
X = ____
assert not {'Churn_Yes','Churn_No','ChurnFlag'} & set(X.columns)"""),
      ('code',"""# <14> 先切分20%测试集；用random_state=42和stratify=y保持类别比例
X_train, X_test, y_train, y_test = ____
# <15> StandardScaler只在X_train上fit；X_test只能transform
scaler = StandardScaler()
X_train_scaled = ____
X_test_scaled = ____
assert len(X_train_scaled) == len(X_train) and len(X_test_scaled) == len(X_test)"""),
      ('code',"""# <16> 用100棵树、随机种子42训练模型
model = RandomForestClassifier(n_estimators=100, random_state=42)
____
# <17> 在标准化后的测试集计算accuracy，保存到acc
acc = ____
print('合成测试集准确率:', round(acc,3))
assert acc > 0.7"""),
    ])


def build(source=SOURCE,target=TARGET):
    source,target=Path(source),Path(target)
    if target.exists():raise FileExistsError(f'refusing to overwrite {target}')
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copytree(source,target)
    try:
        maps=OLD_TO_NEW.copy()
        copied={}
        for old,new in maps.items():
            old_path=target/old;nb=json.loads(old_path.read_text(encoding='utf-8'))
            nb['metadata'].setdefault('ai_contest',{}).update(release='day09-module1-mock-v2',version='2')
            copied[new]=nb
            old_path.unlink()
        # Correct leakage: fit scaler only on training rows; exclude duplicate target encodings.
        lesson=copied['02_知识点详细讲解.ipynb']
        md=[c for c in lesson['cells'] if c['cell_type']=='markdown']
        def replace_md(old_prefix,new):
            cell=next(c for c in md if source_text(c).startswith(old_prefix))
            cell['source']=new
        replace_md('## 步骤 9 特征 X、标签 y、标准化',
          "## 9 构造特征X与标签y（先排除标签泄漏）\ny选Churn_Yes；X删除Churn_Yes、Churn_No和重复编码ChurnFlag。重复保留目标列会让模型直接偷看答案。这里只构造原始特征，不在全体数据上fit标准化器。")
        replace_md('## 步骤 10 相关性热力图',
          "## 10 查看原始特征相关性\n热力图只用于观察特征之间关系，不是模型输入转换；本课先用未标准化的X计算。")
        replace_md('## 步骤 11 标准化前后对比',
          "## 11 观察原始特征分布\n这里只展示划分前的原始tenure分布，不用全体数据fit标准化器。下一步先划分，再只用训练集估计均值和标准差。")
        replace_md('## 步骤 12 划分训练集/测试集',
          "## 12 先划分，再标准化（避免数据泄漏）\ntrain_test_split返回X_train、X_test、y_train、y_test。StandardScaler.fit只在X_train上学习均值/标准差；X_test只调用transform。若在全数据fit，测试集统计量会泄漏进训练流程，评估不再独立。")
        codes=[c for c in lesson['cells'] if c['cell_type']=='code']
        def find_code(needle):return next(c for c in codes if needle in source_text(c))
        find_code("X_scaled = pd.DataFrame(scaler.fit_transform(X)").update(source="""y = enc['Churn_Yes']
# ChurnFlag和Churn_Yes/No都是同一个目标，不可保留在X里
X = enc.drop(columns=['Churn_Yes', 'Churn_No', 'ChurnFlag'])
print('特征列:', len(X.columns), '标签数:', len(y))""")
        find_code('corr = X_scaled.corr()').update(source="""corr = X.corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr, cmap='coolwarm', center=0)
plt.title('步骤10 原始特征相关性（不包含目标列）')
plt.show()""")
        find_code("plt.hist(X_scaled['tenure']").update(source="""plt.figure(figsize=(6,3))
plt.hist(X['tenure'], bins=30)
plt.title('步骤11 原始tenure分布')
plt.xlabel('月数'); plt.ylabel('客户数')
plt.show()""")
        find_code('X_train, X_test, y_train, y_test = train_test_split(\n    X_scaled').update(source="""X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
scaler = StandardScaler()
X_train_scaled = pd.DataFrame(scaler.fit_transform(X_train), index=X_train.index, columns=X.columns)
X_test_scaled = pd.DataFrame(scaler.transform(X_test), index=X_test.index, columns=X.columns)
print('训练/测试行数:', len(X_train_scaled), len(X_test_scaled))
print('训练集标准化均值约为0:', round(float(X_train_scaled['tenure'].mean()), 6))""")
        find_code('model.fit(X_train, y_train)').update(source="""model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_scaled, y_train)
acc = model.score(X_test_scaled, y_test)
print('测试集准确率（合成数据）:', round(acc, 3))
imp = model.feature_importances_
top = np.argsort(imp)[-10:]
plt.figure(figsize=(7,4))
plt.barh([X.columns[i] for i in top], imp[top])
plt.title('前10个特征重要性')
plt.show()""")
        # Preserve old exercises in new numbered names and version metadata.
        out=target
        for filename,nb in copied.items():
            (out/filename).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        # The old timed test contained bare #<n> prompts; provide explicit, line-bound requirements.
        timed=timed_test();timed['metadata']['ai_contest'].update(release='day09-module1-mock-v2',version='2')
        (out/'10_竞赛限时测试.ipynb').write_text(json.dumps(timed,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        (out/'01_前置知识复习.ipynb').write_text(json.dumps(prereq_notebook(),ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        (out/'03_代码阅读与输出预测.ipynb').write_text(json.dumps(reading_notebook(),ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        (out/'09_独立编程.ipynb').write_text(json.dumps(independent_notebook(),ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        (out/'00_今日学习路线.md').write_text(ROUTE,encoding='utf-8')
        (out/'12_今日知识点总结.md').write_text(SUMMARY,encoding='utf-8')
        mapping={'old_release_id':OLD_ID,'new_release_id':NEW_ID,
          'old_to_new_files':maps,
          'new_files':['01_前置知识复习.ipynb','03_代码阅读与输出预测.ipynb','09_独立编程.ipynb','10_竞赛限时测试.ipynb'],
          'unscored_dynamic_review':'11_错题强化动态生成尚未实现；不提供静态文件冒充动态回顾。'}
        stage_root=target.parent.parent.parent
        (stage_root/'legacy_course_id_map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (target/'V06_修订说明.md').write_text('# Day09 V2草稿\n\n补全限时测试题意、修正目标泄漏/标准化次序，并新增无代码骨架独立编程任务。未发布、无自动评分，需审核质量门。\n',encoding='utf-8')
        (target/'README.md').write_text('# Day09 模块一综合流程 V2（未发布）\\n\\n10本Notebook按V2结构编号；原release `day09-module1-mock`保留不变，详细映射见stage根目录`legacy_course_id_map.json`。V2先划分训练/测试再fit scaler，以避免目标泄漏/数据泄漏。限时题有明确题干；独立编程无代码骨架但没有自动评分。质量门NOT RUN。\\n',encoding='utf-8')
        import sys
        sys.path.insert(0,str(ROOT/'shared'))
        import course_manifest
        root_manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
        old_entry=next(r for r in root_manifest['releases'] if r['release_id']==OLD_ID)
        manifest={'version':1,'releases':[{'release_id':NEW_ID,'module':'module1','day':9,
            'title':'模块一综合流程V2（未发布草稿）','description':'V2 staging；改进提示和数据泄漏流程，独立编程无骨架。',
            'version':'2','destination':'模块一专项训练V2/Day09_综合流程','knowledge_points':old_entry.get('knowledge_points',[]),
            'prerequisites':['day01-numpy-v1','day02-pandas-v1','day03-data-cleaning','day04-boolean-iqr','day05-feature-engineering','day08-sklearn'],
            'notebooks':sorted(p.name for p in out.glob('*.ipynb')),
            'datasets':['data/day09_customers.csv'],'estimated_minutes':240,'difficulty':'综合',
            'checksum':course_manifest.tree_checksum(str(out)),
            'quality_gates':[{'result':'NOT RUN','reason':'draft; no answer grader/teacher review'}],
            'published':False}]}
        (target.parent.parent/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    except Exception:
        shutil.rmtree(target,ignore_errors=True)
        raise
    return target


if __name__=='__main__':
    print('Staged unpublished release:',build())
