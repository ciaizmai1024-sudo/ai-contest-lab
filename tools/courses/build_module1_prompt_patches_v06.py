#!/usr/bin/env python3
"""Create unpublished wording/teaching supplements for module1 Days 06–08.
Only Markdown/in-code comments change; published code, data and student notebooks stay untouched.
"""
from __future__ import annotations
import hashlib
import json
import shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'curriculum/releases'
STAGE=ROOT/'staging/v06/module1-prompt-revisions-r2'
COURSES={
 'day02-pandas-v1':{
  'title':'Pandas读取与表格探索V2','destination':'模块一专项训练V2/Day02_Pandas_V2',
  'preludes':{'01_知识点讲解.ipynb':"""## 前置小课：CSV读成表格DataFrame
为什么需要它？竞赛表格通常是CSV；模型/统计前先确认数据是否读对。
`pd.read_csv(filepath, sep=',', header='infer', encoding=None)`返回DataFrame；filepath是相对/绝对文件路径，sep默认逗号，header默认用首行推断列名，encoding应按文件实际编码设置。路径错误会`FileNotFoundError`；编码不一致可能乱码。
`df.shape`返回(行数,列数)元组；`head(n=5)`默认显示前5行；`info()`打印每列类型与非空数，返回None；`describe()`返回数值列统计表。运行示例后修改head的n观察变化，再用data/day02_students.csv自行确认列名与缺失值。
"""},
  'replacements':{},
 },
 'day03-data-cleaning':{
  'title':'Pandas缺失值与重复清洗V2','destination':'模块一专项训练V2/Day03_数据清洗_V2',
  'preludes':{'04_参数填空.ipynb':"""## 参数小课：subset、errors、fillna
`dropna(subset=['math'])`只检查math列是否缺失；`subset`是列名列表，默认不指定时检查所有列。
`pd.to_numeric(text, errors='coerce')`返回数值Series；`errors='coerce'`把不能解析的值转NaN，默认`errors='raise'`会报ValueError。
`fillna(value)`把缺失位置替换为value；`series.mean()`返回均值float，`median()`返回中位数float。每题请先说清要保留的行/列，再选择参数。"""},
  'replacements':{
   '03_函数名填空.ipynb':{
    '# <1> 统计每一列的缺失个数（提示：判断缺失的函数名）':'# <1> 对DataFrame逐列判断NaN；判断结果是布尔表，再sum统计数量。填写判断方法名。',
    "# <2> 把 english 列里的文本 '缺考' 换成缺失值（函数名填空）":"# <2> 用Series替换方法把文字'缺考'改成pd.NA，保留原列并把返回值赋回。",
    "# <3> 删除 english 缺失的行（函数名填空）":"# <3> 删除english列缺失的行；subset已给定，填写DataFrame删缺失方法名。",
    '# <4> 用中位数填补缺失（函数名填空之一：填补）':'# <4> 使用Series填补方法，用该列median()中位数替换缺失。',
    "# <5> 删除 name 重复的记录（函数名填空）":"# <5> 按name判断重复行，只保留第一次出现的记录；填写去重方法名。",
    "# <6> 把 math 列转成整数类型（方法名填空）":"# <6> 把math列转换为int类型；此列须已无缺失或值可转。",
   },
   '04_参数填空.ipynb':{
    "# <1> 只删除 math 列缺失的行（填写 subset 参数）":"# <1> subset要接收列名列表；这里只检查math这一列。",
    "# <2> 把 english 列的文本 '缺考' 换成缺失值（填写被替换的值）":"# <2> 填入要查找的原文字'缺考'，替换目标pd.NA已给出。",
    '# <3> 把文本列转成数字，转不了就变成缺失（填写错误处理参数）':'# <3> errors参数选择把无法转换值变NaN的模式，而不是抛异常。',
    '# <4> 删除 id 这一整列（填写列名参数）':'# <4> columns参数是要删除的列名字符串id。',
    '# <5> 用均值填补 math（填写填补的值）':'# <5> 当前空位是Series聚合方法名：调用mean()求math列均值，再作为fillna填充值。',
    '# <6> 按 class 列去重，保留第一条（填写关键参数取值）':'# <6> keep参数控制保留哪次出现；保留第一次时填写first。',
   },
   '07_独立实训.ipynb':{
    "# <6> 按 gender+tenure 去重（重复注册的客户），结果结果为 dedup":"# <6> 按gender和tenure两列组合去重，保留首次出现行，结果存为dedup。",
   },
  },
 },
 'day04-boolean-iqr':{
  'title':'布尔筛选与IQR边界V2','destination':'模块一专项训练V2/Day04_布尔与IQR_V2',
  'preludes':{'03_函数名填空.ipynb':"""## 分位数、比较与计数
`Series.quantile(q)`中q是0到1之间的小数：0.25为Q1，0.75为Q3，返回数值。
`Series.gt(value)`是greater-than的缩写，逐项返回“大于value”的布尔Series；布尔值的`sum()`统计True个数。
IQR=Q3-Q1；正常范围通常是[Q1-1.5×IQR, Q3+1.5×IQR]。注意下界与上界都要比较。""",
   '04_参数填空.ipynb':"""## 条件筛选与IQR参数
`quantile(0.25)`取Q1；`quantile(0.75)`取Q3。IQR=Q3-Q1，下界=Q1-1.5×IQR，上界=Q3+1.5×IQR。
布尔筛选保留满足所有括号条件的行，多个条件使用`&`并分别加括号；`sort_values(ascending=False)`表示从大到小。
"""},
  'replacements':{
   '03_函数名填空.ipynb':{
    "# <3> 按条件保留正常范围内的行（函数名：条件筛选用的方法，用布尔索引也可以）":"# <3> 对df按布尔条件选行；空位是loc访问器，方括号中保留满足范围的行。",
    "# <4> 统计 amount 列大于 500 的行数（计数函数）":"# <4> gt(500)逐项判断是否严格大于500，sum()统计True的行数。",
    "# <5> 统计 amount 为负数的记录条数（函数名填空：对 True/False 求和）":"# <5> 比较得到布尔Series；填写把True个数相加的Series方法。",
   },
   '04_参数填空.ipynb':{
    '# <1> 取下四分位数（填写分位数参数）':'# <1> Q1是25%分位数，quantile参数填写0.25。',
    '# <2> 取上四分位数':'# <2> Q3是75%分位数，quantile参数填写0.75。',
    '# <3> 写出异常值下界（填写计算式）':'# <3> IQR已经定义为q3-q1；下界=Q1-1.5×IQR。',
    '# <4> 保留 amount 在 [low, q3+1.5*iqr] 之间的行（填写两个条件）':'# <4> 同时保留amount>=low且amount<=上界；两个布尔条件用&连接并分别加括号。',
    '# <5> 按 class 列筛选出二班的学生（填写条件）':'# <5> 只保留class值等于“二班”的行，填写布尔比较表达式。',
    '# <6> 取出 amount 排名前 3 的行（填写排序参数）':'# <6> top3要求最大值在前，因此ascending参数应表示降序。',
   },
  },
 },
 'day06-matplotlib':{
  'title':'Matplotlib图表基础V2','destination':'模块一专项训练V2/Day06_Matplotlib_V2',
  'preludes':{'04_参数填空.ipynb':"""## 先读参数，再填空
`plt.figure(figsize=(宽,高))`中新建画布的figsize单位是英寸，返回Figure；宽/高应为正数。
`plt.hist(x,bins=12)`按数值范围分12组，返回计数/边界/图块；`plt.xticks(rotation=45)`把文字旋转45度。
折线的`marker='o'`会在每个观测点画圆点，`plt.grid(True)`显示网格；`plt.savefig('day06_ex2.png')`把当前图保存为文件，参数是文件名。先修改一项参数、运行，再观察。
"""},
  'replacements':{
   '04_参数填空.ipynb':{
    '# <4> 打开网格（填写参数值 True）':'# <4a> 折线图每个月份显示一个圆点（marker参数值为字符串“o”）',
    'plt.plot(monthly.index.tolist(), monthly.values, marker=____)':'plt.plot(monthly.index.tolist(), monthly.values, marker=____)  # marker为点形状',
    'plt.grid(____)':'plt.grid(____)  # 填True显示网格',
    '# <5> 保存成 png 文件（填写文件名参数）':'# <5> 保存当前月趋势图；下方assert要求文件名为day06_ex2.png',
    'plt.savefig(____)':'plt.savefig(____)  # 填文件名字符串day06_ex2.png',
   },
   '08_限时测试.ipynb':{
    '# 第3题：统计各班数学平均分，结果为 avg':'# 第3题：按class分组，对math求平均；保存为Series avg（索引为班级）',
    '# 第4题：画班级对比柱状图':'# 第4题：横轴用avg的班级索引，柱高用avg的均分值；加标题后显示',
    '____\nassert os.path.exists(\'chart2.png\')':'# 第5题：把当前班级均分图保存为chart2.png；填写保存文件名\n____\nassert os.path.exists(\'chart2.png\')',
   },
  },
 },
 'day07-seaborn':{
  'title':'Seaborn类别统计图V2','destination':'模块一专项训练V2/Day07_Seaborn_V2',
  'preludes':{'04_参数填空.ipynb':"""## 参数与图形含义
`countplot(x=类别列,data=df)`逐类别数行数；`hue=另一类别列`在同一图中拆分颜色。
`pd.crosstab(行标签,列标签)`返回频数DataFrame；`plot(kind='bar',stacked=True)`返回堆叠柱图。
`boxplot(x=类别,y=数值,data=df)`比较分布；`histplot(x,bins=12,kde=True)`把数值分12组并叠加密度曲线。
`heatmap(table,annot=True,fmt='d')`在格内显示整数计数，比例小数应使用`fmt='.2f'`。请注意`annot`是布尔值、`fmt`是格式字符串。
"""},
  'preludes':{'03_函数名填空.ipynb':"""## 看x、y和hue分别表示什么
x是横轴类别；hue是用于分颜色的第二个类别；y是箱线图纵轴数值。`countplot`统计行数，`boxplot`展示分布。
`pd.crosstab`返回交叉频数表；`heatmap`负责把表画成格子图。运行后对照轴标签，不要把计数图说成比例图。
"""},
  'replacements':{
   '03_函数名填空.ipynb':{
    '# <1> 按性别统计各合同类型人数（函数名填空）':'# <1> 画合同类型人数图；x轴是Contract，颜色按gender分组（填写Seaborn图函数名）',
    '# <2> 按 Churn 着色（参数名不变，这里填函数名对应的关键参数名）':'# <2> 在countplot中按Churn列分颜色；填写颜色分组参数名hue',
    '# <3> 画月费箱线图（函数名填空）':'# <3> x=Contract类别、y=MonthlyCharges数值；填写箱线图函数名',
    '# <4> 画 tenure 的直方图并叠加密度曲线（函数名填空）':'# <4> 将tenure分10组并画KDE密度线；填写Seaborn分布图函数名',
    '# <5> 生成合同与流失的交叉表（函数名填空）':'# <5> 统计Contract各类与Churn各类的交叉频数，填写Pandas交叉表函数名',
    '# <6> 把交叉表画成热力图并显示数字（函数名填空）':'# <6> 将tab画成热力图，格内显示整数计数；填写Seaborn图函数名',
   },
   '04_参数填空.ipynb':{
    '# <1> 统计各合同类型人数（填写 x 参数：列名）':'# <1> 横轴按合同类别分组，填写数据列名Contract',
    '# <2> 按性别着色（填写 hue 参数）':'# <2> 颜色按gender列拆分，填写列名字符串',
    '# <3> 堆叠柱状图（填写 kind 与 stacked 参数）':'# <3> 让交叉表画竖直bar，并堆叠成一根柱；依次填写kind和stacked参数值',
    '# <4> 箱线图：x 是合同类型，y 是月费（填写 y 参数）':'# <4> 箱线图纵轴是月费数值；填写列名MonthlyCharges',
    '# <5> tenure 直方图，分 12 组并叠加密度曲线（填写 bins 与 kde 参数）':'# <5> 直方图分12组并显示KDE线；依次填写bins=12与kde=True',
    '# <6> 热力图显示具体数字（填写 annot 与 fmt 参数）':'# <6> 格内显示计数，格式为整数；依次填写annot=True和fmt=\'d\'',
   },
   '08_限时测试.ipynb':{
    '# 第1题：画各班人数计数图':'# 第1题：按class列数每班人数并画计数图，x轴为班级。',
    '# 第2题：画各班数学成绩箱线图':'# 第2题：x轴class、y轴math，画箱线图比较各班成绩分布。',
    '# 第3题：画数学成绩直方图（10 组，带密度曲线）':'# 第3题：用math列画10组直方图并叠加KDE密度曲线。',
    '# 第5题：把交叉表画成带数字的热力图':'# 第5题：把tab画成热力图，格内显示整数频数并使用Blues配色。',
    '# 第6题：画出班级与及格的计数图，用颜色区分是否及格（用 sc 里的 class 与 pass 列）':'# 第6题：x轴class，hue按pass拆颜色；数据来自sc的class与pass两列。',
   },
  },
 },
 'day08-sklearn':{
  'title':'机器学习预处理与随机森林V2','destination':'模块一专项训练V2/Day08_Sklearn_V2',
  'preludes':{'04_参数填空.ipynb':"""## 先区分编码、抽样与模型参数
`pd.get_dummies(data,prefix='Contract',dtype=int)`返回新DataFrame；prefix是列名前缀，dtype=int让指示列为整数。
`train_test_split(X,y,test_size=.3,random_state=7)`返回四个对象：X_train、X_test、y_train、y_test；test_size=.3表示30%留作测试，random_state固定可复现抽样。
`RandomForestClassifier(n_estimators=120,random_state=7)`创建模型；n_estimators是树数量，random_state控制模型随机性。
`plt.barh(y,width)`中y为标签列表、width为条形长度；`heatmap(fmt='.2f')`将数值显示为两位小数。准确率只描述本练习合成样本。
"""},
  'preludes':{'05_完整代码补全.ipynb':"""## 目标列和特征列不能混淆
Churn是要预测的目标。先生成y，再从X排除目标；训练/测试必须按行对应。StandardScaler只能在训练集fit，测试集只transform，避免测试信息泄漏进模型。
"""},
  'preludes':{'07_独立实训.ipynb':"""## 本文件是引导式实训，不是独立编程
这里仍提供了数据和代码步骤框架，适合先练习。真正独立编程应从空白单元自行读数据、组织变量、划分、训练和保存结果；本V2另加09_独立编程任务。
"""},
  'replacements':{
   '04_参数填空.ipynb':{
    "enc = pd.get_dummies(tel[['Contract']], prefix=____, dtype=int)":"# <1> 前缀用于生成Contract_Month-to-month等列名；填写字符串'Contract'\nenc = pd.get_dummies(tel[['Contract']], prefix=____, dtype=int)",
    '# <2> 测试集占 30%，随机种子 7（填写两个参数）':'# <2> 测试集保留30%（test_size=0.3）；random_state=7固定抽样，按顺序填写两个值。',
    '# <3> 用 120 棵树、随机种子 7 建随机森林（填写两个参数）':'# <3> 随机森林树数n_estimators=120，随机种子random_state=7；按顺序填写数值。',
    '# <4> 画特征重要性横向柱状图（填写 barh 参数）':'# <4> 横向条形图：y填特征名imp.index，width填重要性imp.values。',
    '# <5> 相关性热力图显示两位小数（填写 fmt 参数）':'# <5> annot=True时每格显示值；fmt填两位小数格式字符串\'.2f\'。',
   },
   '05_完整代码补全.ipynb':{
    '# <1> 把 Churn 的 Yes/No 变成 1/0，结果结果 y':'# <1> 标签y：Churn为Yes映射1，No映射0。',
    '# <4> 只在训练集上拟合标准化器，并返回两份标准化结果':'# <4> scaler只在X_train上fit_transform；X_test只能transform，避免数据泄漏。',
    '# <5> 训练随机森林并输出测试集准确率':'# <5> 在标准化训练集上fit；用标准化测试集score，准确率只代表合成数据。',
   },
   '07_独立实训.ipynb':{
    '# <4> 标准化：只在训练集上 fit，测试集只用 transform':'# <4> 训练集fit_transform、测试集transform；不要把X_test传给fit。',
    '# <5> 训练随机森林（100 棵树，随机种子 42）并预测测试集':'# <5> 建100棵树的森林，用X_train/y_train训练，再预测X_test。',
    '# <6> 输出测试集准确率，结果为 acc（必须高于 0.6 才算合格）':'# <6> 用预测与y_test计算准确率acc；0.6阈值仅为本组合成练习门槛，不是实际模型性能。',
   },
   '08_限时测试.ipynb':{
    '# 第1题：造出 One-Hot 编码列 enc':'# 第1题：仅将Contract类别做One-Hot，设置清楚的列名前缀并存到enc。',
    '# 第2题：造出特征表 X（tenure、MonthlyCharges 加编码列）':'# 第2题：X包含tenure、MonthlyCharges及One-Hot列；不包含目标Churn。',
    '# 第3题：标签 y（Yes 为 1）':'# 第3题：把Churn的Yes映射为1、No映射为0，形成一维标签y。',
    '# 第4题：划分训练/测试集（25% 测试集，随机种子 1）':'# 第4题：测试集占25%、随机种子1；按y分层保持类别比例。',
    '# 第5题：训练随机森林（60 棵树，随机种子 1）':'# 第5题：创建60棵树、随机种子1的随机森林，并用训练集拟合。',
    '# 第6题：输出测试集准确率，结果为 acc，并断言高于 0.5':'# 第6题：用X_test/y_test计算acc；0.5是本组合成数据流程门槛，不代表现实准确率。',
   },
  },
 },
}

COURSES['day07-seaborn']['preludes'].update({
 '04_参数填空.ipynb':"""## 参数含义与类型
x/hue/y填写列名；kind='bar'画竖柱；stacked=True把不同Churn计数组合堆叠。histplot的bins=12表示12组，kde=True叠加平滑密度线。heatmap的annot=True显示数字，fmt='d'按整数显示。先根据要表达的变量选择参数，再运行检查坐标标签。
"""
})

# Preserve Day08 instructional preambles; adjacent literal dictionary keys in the
# course table would otherwise overwrite one another at import time.
COURSES['day08-sklearn']['preludes'].update({
 '04_参数填空.ipynb':"""## 参数含义与典型范围
`get_dummies(prefix='Contract')`生成清晰列名；train_test_split的test_size=0.3表示保留30%作测试；random_state=7固定抽样。
RandomForestClassifier的n_estimators=120表示树的数量；random_state固定模型随机过程。barh(y,width)中y是类别标签、width是横向长度；fmt='.2f'表示两位小数。
准确率只表示本练习合成数据上的流程检查，不可当作真实客户预测能力。""",
 '05_完整代码补全.ipynb':"""## 目标与训练数据隔离
Churn是目标，y保存其0/1编码；X只包含预测时可获得的特征。train_test_split后只在X_train fit标准化器，X_test只能transform，避免测试数据泄漏。模型在训练集fit，准确率在测试集score。"""
})


def _replace_in_notebook(path, mapping, prelude=None):
    nb=json.loads(path.read_text(encoding='utf-8'))
    for old,new in mapping.items():
        matches=[]
        for cell in nb['cells']:
            if cell.get('cell_type') not in ('markdown','code'):continue
            src=''.join(cell.get('source',[])) if isinstance(cell.get('source',[]),list) else cell.get('source','')
            count=src.count(old)
            if count:matches.append((cell,src,count))
        total=sum(count for _,_,count in matches)
        if total!=1:
            raise ValueError(f'{path.name}: expected one prompt match for {old!r}, found {total}')
        cell,src,_=matches[0]
        cell['source']=src.replace(old,new)
    if prelude:
        first=nb['cells'][0]
        nb['cells'].insert(1,{'cell_type':'markdown','id':'v06-prelude','metadata':{},'source':prelude})
    path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')


def build_all(stage_root=STAGE):
    stage_root=Path(stage_root)
    curriculum=stage_root/'curriculum'
    releases_root=curriculum/'releases'
    existing=[rid for rid in COURSES if (releases_root/(rid+'-v2')).exists()]
    if existing:raise FileExistsError(f'refusing to overwrite staged releases: {existing}')
    root_manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
    old_entries={r['release_id']:r for r in root_manifest['releases'] if r.get('published')}
    staged=[]
    try:
        for rid,config in COURSES.items():
            old=old_entries[rid]
            target=releases_root/(rid+'-v2')
            shutil.copytree(BASE/rid,target)
            for filename,replacements in config['replacements'].items():
                _replace_in_notebook(target/filename,replacements,config.get('preludes',{}).get(filename))
            for path in target.glob('*.ipynb'):
                nb=json.loads(path.read_text(encoding='utf-8'))
                nb.setdefault('metadata',{}).setdefault('ai_contest',{}).update(
                    release=rid+'-v2',version='v06-preview')
                path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            (target/'00_今日学习路线.md').write_text(
                f"# {config['title']}\\n\\n这是保留旧release的V2题干澄清预览。旧ID `{rid}` 不变，V2使用独立destination；代码逻辑不改。本次仅校正参数解释/输入输出，尚未人工审定或配置新版评分。\\n",
                encoding='utf-8')
            (target/'12_今日知识点总结.md').write_text(
                f"# {config['title']} 总结\\n\\n本版本沿用旧课程知识点与数据，补充题目目标、参数含义和边界；题目覆盖映射及教师审阅仍需完成。\\n",
                encoding='utf-8')
            (target/'V06_修订说明.md').write_text(
                '# V2题干澄清预览\\n\\n只修订Markdown提示，不更改任何可执行代码、数据或学生答案；未发布、未配置grader。\\n',
                encoding='utf-8')
            staged.append({'release_id':rid+'-v2','module':old['module'],'day':old['day'],
                'title':config['title'],'description':'未发布V2题干澄清预览；旧release保留。',
                'version':'2','destination':config['destination'],
                'knowledge_points':old.get('knowledge_points',[]),'prerequisites':old.get('prerequisites',[]),
                'notebooks':sorted(p.name for p in target.glob('*.ipynb')),
                'datasets':old.get('datasets',[]),'estimated_minutes':old.get('estimated_minutes',0),
                'difficulty':old.get('difficulty','入门'),'checksum':None,
                'quality_gates':[{'result':'NOT RUN','reason':'draft; prompt clarity edits only'}],
                'published':False})
        import sys
        sys.path.insert(0,str(ROOT/'shared'))
        import course_manifest
        for entry in staged:
            entry['checksum']=course_manifest.tree_checksum(str(releases_root/entry['release_id']))
        curriculum.mkdir(parents=True,exist_ok=True)
        (curriculum/'manifest.json').write_text(json.dumps({'version':1,'releases':staged},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        map_doc={'mapping':{r['release_id'].removesuffix('-v2'):{'old_release_id':r['release_id'].removesuffix('-v2'),
            'v06_release_id':r['release_id'],'status':'staged unpublished; old copy preserved'} for r in staged}}
        (stage_root/'legacy_release_map.json').write_text(json.dumps(map_doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (stage_root/'README.md').write_text('# Module1 V2 prompt patches\n\nSix module-one V2 patch releases are staged with `published=false`; no production manifest or student folders were changed. These are an intermediate text-only bundle; see `module1-autonomy-v2` for the consolidated Day01–Day09 draft.\n',encoding='utf-8')
    except Exception:
        for rid in COURSES:
            target=releases_root/(rid+'-v2')
            if target.exists():shutil.rmtree(target)
        raise
    return staged


if __name__=='__main__':
    for entry in build_all():print('STAGED NOT PUBLISHED',entry['release_id'],entry['checksum']['value'][:12])
