"""Day07 Seaborn 统计图表 (模块一专项训练, 校内功能复刻版)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day07 Seaborn。数据为合成教学数据。"
PRE = ("import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"
       "import pandas as pd\nimport seaborn as sns\n"
       "sns.set_theme()\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False")

LESSON = [
("md", "# Day07 · Seaborn 统计图表\n" + NOTE + "\n\n"
 "**学习目标**：会用 Seaborn 画计数图、箱线图、密度图；会用交叉表和堆叠条形图回答“分类之间的关系”；"
 "理解 Seaborn 是“按列名画图”，所以列名一定要写对。\n\n"
 "**竞赛提示**：官方样题里要用计数图（hue 着色）展示流失客户分布，用箱线图看异常值。\n\n"
 "> 版本提示：本机 Seaborn 为 0.13，`countplot` 不支持 `multiple=` 参数；要做“堆叠柱状图”"
 "请用 pandas 的 `表.plot(kind='bar', stacked=True)`。考试按本机可用的写法写。"),
("code", PRE + "\nprint('seaborn', sns.__version__)"),
("md", "## 1. countplot：数一数每个类别有多少\n最小示例：3 个班的人数。Seaborn 直接写列名（`x='列名'`），并传 `data=表`。"),
("code", """df = pd.DataFrame({'class': ['一班', '二班', '一班', '三班', '一班']})
sns.countplot(x='class', data=df)
plt.title('各班人数')
plt.show()"""),
("md", "## 2. hue：按第二个分类着色；堆叠图用 pandas\n`hue=` 分组着色（默认并排），适合看“每个类别里各占多少”；"
 "要堆叠就把交叉表交给 pandas：`crosstab(...).plot(kind='bar', stacked=True)`。"),
("code", """d = pd.DataFrame({'class': ['一班', '一班', '二班', '二班', '二班'],
                  'pass': ['通过', '未通过', '通过', '通过', '未通过']})
sns.countplot(x='class', hue='pass', data=d)
plt.title('各班通过情况（并排对比）')
plt.show()
tab = pd.crosstab(d['class'], d['pass'])
tab.plot(kind='bar', stacked=True)
plt.title('各班通过情况（堆叠图）')
plt.show()"""),
("md", "## 3. boxplot 箱线图：看分布和异常值\n`boxplot(x='类别列', y='数值列')`。箱体外的点是异常值候选，"
 "配合 Day04 的 IQR 判断。"),
("code", """d = pd.DataFrame({'class': ['一班', '一班', '一班', '二班', '二班', '二班'],
                  'math': [88, 72, 95, 60, 65, 30]})
sns.boxplot(x='class', y='math', data=d)
plt.title('两班数学成绩箱线图')
plt.show()"""),
("md", "## 4. histplot / kdeplot：看数值分布\n`histplot(数据, bins=10, kde=True)` 直方图加密度曲线；"
 "`kdeplot` 只画密度曲线（核密度）。"),
("code", """sc = pd.DataFrame({'math': [65, 70, 72, 75, 75, 80, 82, 88, 90, 95]})
sns.histplot(sc['math'], bins=5, kde=True)
plt.title('数学成绩分布（直方图+核密度）')
plt.show()"""),
("md", "## 5. 交叉表 crosstab + 热力图\n`pd.crosstab(行列, 列列)` 统计两个分类的组合个数；"
 "再用 `sns.heatmap(表, annot=True, fmt='d')` 画成热力图，`annot=True` 显示数字。"),
("code", """d = pd.DataFrame({'class': ['一班', '一班', '二班', '二班', '二班'],
                  'pass': ['通过', '未通过', '通过', '通过', '未通过']})
tab = pd.crosstab(d['class'], d['pass'])
print(tab)
sns.heatmap(tab, annot=True, fmt='d', cmap='Blues')
plt.title('班级与通过情况热力图')
plt.show()"""),
("md", "## 小结\n- 类别计数：`sns.countplot(x='列', data=df)`\n"
 "- 着色对比：`hue=`；堆叠柱状图：`crosstab(...).plot(kind='bar', stacked=True)`\n- 分布与异常值：`sns.boxplot(x='类别', y='数值', data=df)`\n"
 "- 密度：`sns.histplot(..., kde=True)`、`sns.kdeplot(...)`\n- 两个分类的关系：`pd.crosstab` + `sns.heatmap(annot=True)`"),
]

DEMO = [
("md", "【教学提示】用电信数据讲三件事：什么图看类别分布（countplot）、什么图看金额异常（boxplot）、"
 "怎么回答“合同越长是不是流失越少”（crosstab + 堆叠图）。"),
("code", """# 【教师演示】同一份数据，三种图回答三个问题
tel = pd.read_csv('data/day07_telco.csv')
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
sns.countplot(x='Contract', data=tel, ax=axes[0])
axes[0].set_title('客户合同类型分布')
sns.boxplot(x='Contract', y='MonthlyCharges', data=tel, ax=axes[1])
axes[1].set_title('不同合同的月费分布（找异常值）')
sns.countplot(x='Contract', hue='Churn', data=tel, ax=axes[2])
axes[2].set_title('各合同类型的流失对比（hue 着色）')
fig.tight_layout()
fig.savefig('day07_teacher_demo.png')
plt.show()
import os
print('已保存:', os.path.exists('day07_teacher_demo.png'))
print(pd.crosstab(tel['Contract'], tel['Churn']))"""),
]

FILL_FN = [
("md", "# 03 函数名填空\n" + NOTE + "\n\n只缺 **函数名/方法名**。数据 `data/day07_telco.csv`"
 "（列：gender, Contract, tenure, MonthlyCharges, Churn）。先运行下面的准备单元格。"),
("code", PRE + """
tel = pd.read_csv('data/day07_telco.csv')
# <1> 按性别统计各合同类型人数（函数名填空）
sns.⦇countplot⦈(x='Contract', hue='gender', data=tel)
plt.show()"""),
("code", """# <2> 按 Churn 着色（参数名不变，这里填函数名对应的关键参数名）
sns.countplot(x='Contract', ⦃hue='Churn'⦄, data=tel)
plt.show()
# <3> 画月费箱线图（函数名填空）
sns.⦇boxplot⦈(x='Contract', y='MonthlyCharges', data=tel)
plt.show()"""),
("code", """# <4> 画 tenure 的直方图并叠加密度曲线（函数名填空）
sns.⦇histplot⦈(tel['tenure'], bins=10, kde=True)
plt.show()
# <5> 生成合同与流失的交叉表（函数名填空）
tab = pd.⦇crosstab⦈(tel['Contract'], tel['Churn'])
print(tab)
# <6> 把交叉表画成热力图并显示数字（函数名填空）
sns.⦇heatmap⦈(tab, annot=True, fmt='d', cmap='Blues')
plt.show()"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n函数名已给出，只缺 **参数或取值**。数据同上。"),
("code", PRE + """
tel = pd.read_csv('data/day07_telco.csv')
# <1> 统计各合同类型人数（填写 x 参数：列名）
sns.countplot(x=⦃'Contract'⦄, data=tel)
plt.show()"""),
("code", """# <2> 按性别着色（填写 hue 参数）
sns.countplot(x='Contract', hue=⦃'gender'⦄, data=tel)
plt.show()
# <3> 堆叠柱状图（填写 kind 与 stacked 参数）
pd.crosstab(tel['Contract'], tel['Churn']).plot(kind=⦃'bar'⦄,
                                               stacked=⦃True⦄)
plt.show()"""),
("code", """# <4> 箱线图：x 是合同类型，y 是月费（填写 y 参数）
sns.boxplot(x='Contract', y=⦃'MonthlyCharges'⦄, data=tel)
plt.show()
# <5> tenure 直方图，分 12 组并叠加密度曲线（填写 bins 与 kde 参数）
sns.histplot(tel['tenure'], bins=⦃12⦄,
             kde=⦃True⦄)
plt.show()"""),
("code", """# <6> 热力图显示具体数字（填写 annot 与 fmt 参数）
cross = pd.crosstab(tel['Contract'], tel['Churn'])
sns.heatmap(cross, annot=⦃True⦄,
            fmt=⦃'d'⦄, cmap='Blues')
plt.show()"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n补出 **完整语句**。数据 `data/day07_telco.csv`。"),
("code", PRE + """
tel = pd.read_csv('data/day07_telco.csv')
# <1> 画“各合同类型中流失与未流失”的堆叠计数图
⟦sns.countplot(x='Contract', hue='Churn', data=tel)⟧
plt.title('合同类型与流失')
plt.show()"""),
("code", """# <2> 画出不同合同类型的月费箱线图（用来找异常值）
⟦sns.boxplot(x='Contract', y='MonthlyCharges', data=tel)⟧
plt.show()
# <3> 生成合同类型与是否流失的交叉表，结果为 tab
tab = ⟦pd.crosstab(tel['Contract'], tel['Churn'])⟧
print(tab)"""),
("code", """# <4> 把交叉表画成带数字的热力图
⟦sns.heatmap(tab, annot=True, fmt='d', cmap='Blues')⟧
plt.show()
# <5> 创建一行两列子图，并在左图画 tenure 密度曲线（核密度）
fig, axes = ⟦plt.subplots(1, 2, figsize=(9, 3))⟧
sns.kdeplot(tel['tenure'], ax=axes[0])
axes[0].set_title('在网时长密度')
fig.tight_layout()
plt.show()"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n数据 `data/day07_telco.csv`。修改后必须能运行且 `assert` 通过。"),
("md", "### 错误 1：漏写 data 参数（Seaborn 按列名画图，必须告诉它用哪张表）"),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
sns.set_theme()
tel = pd.read_csv('data/day07_telco.csv')
sns.countplot(x='Contract')
print('错误1已修复')"""),
("md", "### 错误 2：histplot 用了旧版 kind 参数"),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
sns.histplot(tel['tenure'], kind='kde')
print('错误2已修复')"""),
("md", "### 错误 3：crosstab 写错列名"),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
tab = pd.crosstab(tel['Contract'], tel['Churnn'])
assert tab.shape[0] >= 2
print('错误3已修复')"""),
("md", "### 错误 4：热力图把文本表传了进去"),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
sns.heatmap(tel[['gender', 'Contract']], annot=True)
print('错误4已修复')"""),
("md", "### 错误 5：fmt='d' 用在小数热力图上（整数格式无法显示小数）"),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
ratio = pd.crosstab(tel['Contract'], tel['Churn'], normalize='index')
sns.heatmap(ratio, annot=True, fmt='d')
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
sns.set_theme()
tel = pd.read_csv('data/day07_telco.csv')
sns.countplot(x='Contract', data=tel)
assert len(plt.gca().patches) > 0
print('错误1已修复')"""),
("md", ""),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
sns.kdeplot(tel['tenure'])
print('错误2已修复')"""),
("md", ""),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
tab = pd.crosstab(tel['Contract'], tel['Churn'])
assert tab.shape[0] >= 2
print('错误3已修复')"""),
("md", ""),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
sns.heatmap(pd.crosstab(tel['gender'], tel['Contract']), annot=True, fmt='d')
print('错误4已修复')"""),
("md", ""),
("code", """import matplotlib
matplotlib.use('Agg')
import pandas as pd
import seaborn as sns
tel = pd.read_csv('data/day07_telco.csv')
ratio = pd.crosstab(tel['Contract'], tel['Churn'], normalize='index')
sns.heatmap(ratio, annot=True, fmt='.2f')
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 用统计图回答竞赛问题\n" + NOTE +
 "\n\n数据 `data/day07_telco.csv`。回答三个问题：哪种合同的客户最多？哪种合同的月费异常值最多？"
 "合同越长是不是流失比例越低？"),
("code", PRE + """
tel = pd.read_csv('data/day07_telco.csv')
# <1> 画出各合同类型的计数图，并加标题
fig, ax = plt.subplots(figsize=(5, 3))
sns.countplot(x='Contract', data=tel, ax=ax)
⟦ax.set_title('合同类型客户数')⟧
plt.show()"""),
("code", """# <2> 画出“合同类型 × 是否流失”的堆叠计数图（看流失占比）
⟦sns.countplot(x='Contract', hue='Churn', data=tel)⟧
plt.show()
# <3> 画出不同合同类型的月费箱线图
⟦sns.boxplot(x='Contract', y='MonthlyCharges', data=tel)⟧
plt.show()"""),
("code", """# <4> 生成合同类型与流失的交叉表，结果为 tab
tab = ⟦pd.crosstab(tel['Contract'], tel['Churn'])⟧
print(tab)
# <5> 按行归一化（每行加起来等于 1），结果为 ratio
ratio = ⟦pd.crosstab(tel['Contract'], tel['Churn'], normalize='index')⟧
print(ratio.round(3))"""),
("code", """# <6> 把 ratio 画成热力图，显示两位小数
⟦sns.heatmap(ratio, annot=True, fmt='.2f', cmap='Reds')⟧
plt.show()
# 结论请用文字写在下面的单元格里（人工评分）
print('结论示例：两年合同的客户流失比例最低。')"""),
]

TEST = [
("md", "# 08 限时测试 · Day07（30 分钟）\n" + NOTE + "\n\n数据 `data/day07_scores.csv`（列：class, math, english）。补全 6 处。"),
("code", PRE + """
sc = pd.read_csv('data/day07_scores.csv')
# 第1题：画各班人数计数图
⟦sns.countplot(x='class', data=sc)⟧
plt.show()
# 第2题：画各班数学成绩箱线图
⟦sns.boxplot(x='class', y='math', data=sc)⟧
plt.show()"""),
("code", """# 第3题：画数学成绩直方图（10 组，带密度曲线）
⟦sns.histplot(sc['math'].dropna(), bins=10, kde=True)⟧
plt.show()
# 第4题：生成班级与“是否及格（math>=60）”的交叉表，结果为 tab
tab = ⟦pd.crosstab(sc['class'], sc['math'] >= 60)⟧
print(tab)"""),
("code", """# 第5题：把交叉表画成带数字的热力图
⟦sns.heatmap(tab, annot=True, fmt='d')⟧
plt.show()
# 第6题：画出班级与及格的计数图，用颜色区分是否及格（用 sc 里的 class 与 pass 列）
sc['pass'] = sc['math'] >= 60
⟦sns.countplot(x='class', hue='pass', data=sc)⟧
plt.show()
print('Day07 测试完成')"""),
]


def telco_csv():
    header = "gender,Contract,tenure,MonthlyCharges,Churn"
    rows = []
    for i in range(40):
        gender = "Male" if i % 2 else "Female"
        contract = ["Month-to-month", "One year", "Two year"][i % 3]
        tenure = 1 + (i * 5) % 70
        charge = round(20 + (i * 6.1) % 75, 2)
        if i == 7:
            charge = 512.40          # 异常高消费（箱线图会显示为异常值）
        churn = "Yes" if contract == "Month-to-month" and i % 3 == 0 else ("Yes" if i % 11 == 0 else "No")
        rows.append(f"{gender},{contract},{tenure},{charge},{churn}")
    return "\n".join([header] + rows) + "\n"


def scores_csv():
    header = "class,math,english"
    rows = []
    for i in range(48):
        cls = "一班" if i % 2 == 0 else "二班"
        math = "" if i % 19 == 0 else str(45 + (i * 11) % 55)
        english = str(50 + (i * 13) % 50)
        rows.append(f"{cls},{math},{english}")
    return "\n".join([header] + rows) + "\n"


DAY = {
    "id": "day07-seaborn", "module": "module1", "day": 7,
    "title": "Seaborn 计数图、箱线图、密度图与交叉表", "difficulty": "进阶", "minutes": 240,
    "dest": "模块一专项训练/Day07_Seaborn",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE,
                  "07_独立实训": PRACTICE, "08_限时测试": TEST},
    "bugfix": (BUGS, FIXED),
    "practice": PRACTICE, "test": TEST,
    "data": {"day07_telco.csv": telco_csv(), "day07_scores.csv": scores_csv()},
    "readme": "# Day07 · Seaborn 统计图表\n\n"
              "**今天学什么**：countplot 计数图、hue 与堆叠图、boxplot 箱线图、histplot/kdeplot、"
              "pd.crosstab 交叉表与 heatmap 热力图。\n\n"
              "**顺序（约 4 小时）**：01 讲解 → 03 函数名填空 → 04 参数填空 → 05 完整补全 → 06 错误修复 → 07 独立实训 → 08 限时测试。\n\n"
              "数据为合成教学数据（含 1 个故意设置的超高月费，便于在箱线图中观察异常值）。\n",
}

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel, "gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
