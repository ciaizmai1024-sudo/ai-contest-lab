"""题库 · Matplotlib 20 题 (对应 Day06).

图形题用"断言/可检查属性"判定：填空后必须能运行，并且图里确实有对应的东西。
"""
from common import PRE, q

S = ("df = pd.DataFrame({'city': ['南京', '苏州', '无锡'],\n"
     "                   'amount': [120, 80, 60],\n"
     "                   'month': ['1月', '2月', '3月'],\n"
     "                   'sales': [10, 25, 40]})")

Q = [
q("mp-01", 6, "Matplotlib/柱状图", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.____(df['city'], df['amount'])
assert len(plt.gca().patches) == 3
print('柱数:', len(plt.gca().patches))""", "bar", expected="柱数: 3", accepted=["bar"],
  why="柱状图函数是 plt.bar"),
q("mp-02", 6, "Matplotlib/柱状图", "output", PRE + S + """
plt.figure(figsize=(4, 2))
plt.bar(df['city'], df['amount'])
print(len(plt.gca().patches))""", "3", why="每个类别一个矩形"),
q("mp-03", 6, "Matplotlib/柱状图", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.bar(df['city'], df['amount'])
plt.____('城市')
assert plt.gca().get_xlabel() == '城市'
print('ok')""", "xlabel", expected="ok", accepted=["xlabel"], why="x 轴标签"),
q("mp-04", 6, "Matplotlib/柱状图", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.bar(df['city'], df['amount'])
plt.ylabel(____)
assert plt.gca().get_ylabel() == '金额'
print('ok')""", "'金额'", expected="ok", accepted=["'金额'", '"金额"'], why="y 轴标签"),
q("mp-05", 6, "Matplotlib/标题", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.bar(df['city'], df['amount'])
plt.____('各城市金额')
assert '各城市金额' in plt.gca().get_title()
print('ok')""", "title", expected="ok", accepted=["title"], why="标题"),
q("mp-06", 6, "Matplotlib/横向柱", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.____(df['city'], df['amount'])   # 横向柱状图, 特征重要性就用它
assert len(plt.gca().patches) == 3
print('ok')""", "barh", expected="ok", accepted=["barh"], why="barh 横向柱状图"),
q("mp-07", 6, "Matplotlib/折线图", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.____(df['month'], df['sales'])   # 看趋势用这个
assert len(plt.gca().lines) == 1
print('线数:', len(plt.gca().lines))""", "plot", expected="线数: 1", accepted=["plot"], why="折线图"),
q("mp-08", 6, "Matplotlib/折线图", "output", PRE + S + """
plt.figure(figsize=(4, 2))
plt.plot(df['month'], df['sales'], marker='o')
print(len(plt.gca().lines[0].get_xydata()))""", "3", why="3 个点"),
q("mp-09", 6, "Matplotlib/散点图", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.____(df['amount'], df['sales'])  # 看两个数值的关系
assert len(plt.gca().collections) >= 1 or len(plt.gca().get_children()) > 2
print('ok')""", "scatter", expected="ok", accepted=["scatter"], why="散点图"),
q("mp-10", 6, "Matplotlib/直方图", "blank", PRE + """
data = [1, 1, 2, 3, 5, 8, 8, 8, 13]
plt.figure(figsize=(4, 2))
plt.____(data, bins=3)
assert len(plt.gca().patches) == 3
print('柱子数:', len(plt.gca().patches))""", "hist", expected="柱子数: 3", accepted=["hist"],
  why="直方图看分布"),
q("mp-11", 6, "Matplotlib/直方图", "blank", PRE + """
data = list(range(20))
plt.figure(figsize=(4, 2))
plt.hist(data, bins=____)
assert len(plt.gca().patches) == 4
print('ok')""", "4", expected="ok", accepted=["4"], why="bins 决定组数"),
q("mp-12", 6, "Matplotlib/画布", "output", PRE + S + """
fig, ax = plt.subplots(figsize=(4, 2))
ax.bar(df['city'], df['amount'])
print(len(fig.axes))""", "1", why="subplots 返回一个画布和一个子图"),
q("mp-13", 6, "Matplotlib/子图", "output", PRE + S + """
fig, axes = plt.subplots(1, 2, figsize=(6, 2))
axes[0].bar(df['city'], df['amount'])
axes[1].plot(df['month'], df['sales'])
print(len(fig.axes))""", "2", why="一行两列共两个子图"),
q("mp-14", 6, "Matplotlib/子图", "blank", PRE + S + """
fig, axes = plt.subplots(1, 2, figsize=(6, 2))
axes[____].bar(df['city'], df['amount'])   # 左边第一个子图
axes[1].plot(df['month'], df['sales'])
print(type(fig.axes[0].containers[0]).__name__)""", "0", expected="BarContainer", accepted=["0"],
  why="axes 是列表, 从 0 开始"),
q("mp-15", 6, "Matplotlib/保存图片", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.bar(df['city'], df['amount'])
import os, tempfile
path = os.path.join(tempfile.gettempdir(), 'ai_contest_mpl_tmp.png')
plt.____(path)             # 保存到临时目录，避免污染题库工作区
assert os.path.exists(path)
os.remove(path)
print('saved')""", "savefig", expected="saved", accepted=["savefig"], why="savefig保存当前图；题库验证使用临时文件"),
q("mp-16", 6, "Matplotlib/刻度", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.bar(df['city'], df['amount'])
plt.xticks(rotation=____)   # 刻度文字容易重叠, 旋转一下
assert abs(plt.gca().get_xticklabels()[0].get_rotation()) == 45
print('ok')""", "45", expected="ok", accepted=["45", "45, ha='right'"], why="rotation 旋转刻度文字"),
q("mp-17", 6, "Matplotlib/网格", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.plot(df['month'], df['sales'])
plt.grid(____)                      # 打开网格线
assert all(l.get_visible() for l in plt.gca().xaxis.get_gridlines())
print('ok')""", "True", expected="ok", accepted=["True"], why="plt.grid(True) 打开网格"),
q("mp-18", 6, "Matplotlib/图例", "blank", PRE + S + """
plt.figure(figsize=(4, 2))
plt.plot(df['month'], df['sales'], label='销量')
plt.____()
assert plt.gca().get_legend() is not None
print('ok')""", "legend", expected="ok", accepted=["legend"], why="有 label 才能显示图例"),
q("mp-19", 6, "Matplotlib/DataFrame 绘图", "output", PRE + S + """
df.plot(kind='bar', x='city', y='amount', figsize=(4, 2))
print(len(plt.gca().containers[0].patches))""", "3", why="DataFrame.plot 也能画, kind 决定图型", level="进阶"),
q("mp-20", 6, "Matplotlib/综合", "blank", PRE + S + """
by = df.groupby('city')['amount'].sum()
plt.figure(figsize=(4, 2))
plt.bar(by.index.tolist(), by.values)
plt.title('各城市合计金额')
assert len(plt.gca().patches) == ____
print('ok')""", "3", expected="ok", accepted=["3", "len(by)"],
  why="先把数据聚合再画图, 是竞赛标准做法"),
]
