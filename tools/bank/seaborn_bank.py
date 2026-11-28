"""题库 · Seaborn 20 题 (对应 Day07)."""
from common import PRE, q

SEAB = "import seaborn as sns\n"
S = ("df = pd.DataFrame({'city': ['南京', '苏州', '无锡', '南京', '苏州'],\n"
     "                   'Churn': ['是', '否', '是', '否', '否'],\n"
     "                   'tenure': [3, 24, 8, 40, 15],\n"
     "                   'amount': [30, 80, 20, 90, 55]})")

Q = [
q("se-01", 7, "Seaborn/计数图", "blank", PRE + SEAB + S + """
ax = sns.____(x='city', data=df)
assert len(ax.patches) == 3
print('ok')""", "countplot", expected="ok", accepted=["countplot"], why="类别计数图"),
q("se-02", 7, "Seaborn/计数图", "output", PRE + SEAB + S + """
sns.countplot(x='Churn', data=df)
print(len(plt.gca().patches))""", "2", why="两个类别两根柱"),
q("se-03", 7, "Seaborn/着色", "blank", PRE + SEAB + S + """
sns.countplot(x='city', ____='Churn', data=df)
assert len(plt.gca().patches) == 6
print('柱数:', len(plt.gca().patches))""", "hue", expected="柱数: 6", accepted=["hue"],
  why="hue 按第二个分类着色, 每个类别一根柱"),
q("se-04", 7, "Seaborn/着色", "blank", PRE + SEAB + S + """
sns.countplot(x=____, data=df)
assert len(plt.gca().patches) == 3
print('ok')""", "'city'", expected="ok", accepted=["'city'", '"city"'], why="按列名画图"),
q("se-05", 7, "Seaborn/箱线图", "blank", PRE + SEAB + S + """
ax = sns.____(x='Churn', y='amount', data=df)
assert len(ax.patches) == 2
print('箱体数:', len(ax.patches))""", "boxplot", expected="箱体数: 2", accepted=["boxplot"],
  why="箱线图看分布与异常值"),
q("se-06", 7, "Seaborn/箱线图", "output", PRE + SEAB + S + """
sns.boxplot(x='Churn', y='tenure', data=df)
print(len(plt.gca().patches))""", "2", why="每个类别一个箱体"),
q("se-07", 7, "Seaborn/箱线图", "blank", PRE + SEAB + S + """
sns.boxplot(x='Churn', y=____, data=df)     # 看金额分布
assert len(plt.gca().patches) == 2
print('ok')""", "'amount'", expected="ok", accepted=["'amount'", '"amount"'], why="y 必须是数值列"),
q("se-08", 7, "Seaborn/直方图", "blank", PRE + SEAB + S + """
ax = sns.____(df['tenure'], bins=4)
assert len(ax.patches) == 4
print('ok')""", "histplot", expected="ok", accepted=["histplot"], why="直方图"),
q("se-09", 7, "Seaborn/直方图", "blank", PRE + SEAB + S + """
sns.histplot(df['tenure'], bins=____, kde=True)
assert len(plt.gca().patches) == 3
print('ok')""", "3", expected="ok", accepted=["3"], why="bins 组数, kde 密度曲线"),
q("se-10", 7, "Seaborn/密度图", "blank", PRE + SEAB + S + """
ax = sns.____(x='tenure', data=df)   # 核密度曲线
assert len(ax.lines) >= 1
print('ok')""", "kdeplot", expected="ok", accepted=["kdeplot"], why="密度曲线"),
q("se-11", 7, "Seaborn/密度图", "output", PRE + SEAB + S + """
sns.kdeplot(x='amount', hue='Churn', data=df)
print(len(plt.gca().lines))""", "2", why="每个类别一条曲线"),
q("se-12", 7, "Seaborn/散点图", "blank", PRE + SEAB + S + """
ax = sns.____(x='tenure', y='amount', hue='Churn', data=df)
assert len(ax.collections) >= 1
print('ok')""", "scatterplot", expected="ok", accepted=["scatterplot"], why="分组散点图"),
q("se-13", 7, "Seaborn/柱状图", "blank", PRE + SEAB + S + """
ax = sns.barplot(x='city', y='amount', data=df)     # 柱高默认是均值
assert len(ax.patches) == ____
print('柱数:', len(plt.gca().patches))""", "3", expected="柱数: 3", accepted=["3"],
  why="barplot 会先按类别聚合(默认均值, 带误差线)"),
q("se-14", 7, "Seaborn/柱状图", "output", PRE + SEAB + S + """
sns.barplot(x='Churn', y='amount', data=df)
print(round(float(plt.gca().patches[0].get_height()), 2))""", "25.0", why="第一类(否)的平均金额"),
q("se-15", 7, "Seaborn/交叉表", "output", PRE + SEAB + S + """
t = pd.crosstab(df['city'], df['Churn'])
print(t.to_dict('index')['南京'])""", "{'否': 1, '是': 1}", why="交叉表计数"),
q("se-16", 7, "Seaborn/热力图", "blank", PRE + SEAB + S + """
t = pd.crosstab(df['city'], df['Churn'])
ax = sns.____(t, annot=True, fmt='d')
assert len(ax.texts) == 6
print('格子数:', len(ax.texts))""", "heatmap", expected="格子数: 6", accepted=["heatmap"],
  why="热力图展示交叉表"),
q("se-17", 7, "Seaborn/热力图", "blank", PRE + SEAB + S + """
t = pd.crosstab(df['city'], df['Churn'])
sns.heatmap(t, annot=____, fmt='d')   # 格子里要显示数字
assert any(a.get_text().isdigit() for a in plt.gca().texts)
print('ok')""", "True", expected="ok", accepted=["True"], why="annot=True 写数字"),
q("se-18", 7, "Seaborn/主题", "blank", PRE + SEAB + S + """
sns.____()           # 统一整体风格
ax = sns.countplot(x='city', data=df)
assert len(ax.patches) == 3
print('ok')""", "set_theme", expected="ok", accepted=["set_theme", "set"], why="seaborn 主题设置"),
q("se-19", 7, "Seaborn/子图", "output", PRE + SEAB + S + """
fig, axes = plt.subplots(1, 2, figsize=(6, 2))
sns.countplot(x='city', ax=axes[0], data=df)
sns.boxplot(x='Churn', y='amount', ax=axes[1], data=df)
print(len(fig.axes))""", "2", why="ax= 指定画在哪个子图"),
q("se-20", 7, "Seaborn/综合", "blank", PRE + SEAB + S + """
fig, axes = plt.subplots(1, 2, figsize=(7, 2))
sns.countplot(x='Churn', ax=axes[0], data=df)
sns.____(x='Churn', y='tenure', ax=axes[1], data=df)
assert len(axes[1].patches) == 2
print('ok')""", "boxplot", expected="ok", accepted=["boxplot"],
  why="一张图看类别数量, 一张图看数值分布", level="进阶"),
]
