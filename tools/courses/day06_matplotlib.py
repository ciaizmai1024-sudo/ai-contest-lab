"""Day06 Matplotlib 图表 (模块一专项训练, 校内功能复刻版)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day06 Matplotlib。数据为合成教学数据。"
PRE = ("import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False")

LESSON = [
("md", "# Day06 · Matplotlib 基础图表\n" + NOTE + "\n\n"
 "**学习目标**：会画柱状图、直方图、折线图；会加标题和坐标轴标签；会用子图；会保存图片文件。\n\n"
 "**注意**：本镜像里有中文字体（文泉驿正黑），但要设置一次字体参数，否则中文会变成方块。"
 "下面第一个单元格就是固定写法，画图前都要先运行它。"),
("code", PRE + "\nprint('matplotlib', matplotlib.__version__)"),
("md", "## 1. 柱状图 bar：比较类别的大小\n最小示例：三个城市的人数。`bar(x值, y值)`。"),
("code", """cities = ['南京', '苏州', '无锡']
counts = [12, 8, 15]
plt.figure(figsize=(5, 3))
plt.bar(cities, counts)
plt.xlabel('城市')
plt.ylabel('人数')
plt.title('各城市人数')
plt.show()"""),
("md", "## 2. 直方图 hist：看一列数值的分布\n`hist(数据, bins=10)`。bins 是分组数，太小看不出形状，太大太碎。"),
("code", """import pandas as pd
scores = pd.read_csv('data/day06_scores.csv')
plt.figure(figsize=(5, 3))
plt.hist(scores['math'].dropna(), bins=10)
plt.xlabel('数学成绩')
plt.ylabel('人数')
plt.title('数学成绩分布')
plt.show()"""),
("md", "## 3. 折线图 plot：看变化趋势\n`plot(x, y)`。可以加 `marker='o'` 显示数据点。"),
("code", """month = [1, 2, 3, 4, 5, 6]
sales = [32, 41, 38, 55, 61, 70]
plt.figure(figsize=(5, 3))
plt.plot(month, sales, marker='o')
plt.xlabel('月份')
plt.ylabel('销量')
plt.title('销量趋势')
plt.grid(True)
plt.show()"""),
("md", "## 4. 两条线 + 图例 legend\n同一个图上画两条线时，必须给每条线写 `label=`，再调用 `plt.legend()`。"),
("code", """a = [30, 35, 42, 50, 58]
b = [25, 28, 33, 39, 47]
plt.figure(figsize=(5, 3))
plt.plot(a, label='一班')
plt.plot(b, label='二班')
plt.legend()
plt.title('两班成绩趋势')
plt.show()"""),
("md", "## 5. 子图 subplots：一张图里放多个小图\n`fig, axes = plt.subplots(1, 2)` 得到两个小图，用 `axes[0].xxx()` 分别画。"),
("code", """fig, axes = plt.subplots(1, 2, figsize=(8, 3))
axes[0].hist(scores['math'].dropna(), bins=8)
axes[0].set_title('数学分布')
axes[1].bar(['南京', '苏州', '无锡'], [12, 8, 15])
axes[1].set_title('城市人数')
fig.tight_layout()
plt.show()"""),
("md", "## 6. 保存图片 savefig\n考试要求“保存图片”时，用 `plt.savefig('my_chart.png')`（放在 `plt.show()` 之前）。"
 "保存后可以用 `os.path.exists` 检查文件是否生成。"),
("code", """import os
plt.figure(figsize=(4, 2))
plt.bar(['A', 'B'], [3, 5])
plt.savefig('day06_demo.png')
plt.show()
print('图片已生成:', os.path.exists('day06_demo.png'))"""),
("md", "## 小结（考试常用套路）\n```\nfig, ax = plt.subplots(figsize=(6, 4))\nax.hist(df['列'], bins=10)\nax.set_xlabel('...')\nax.set_ylabel('...')\nax.set_title('...')\nfig.savefig('chart.png')\n```\n"
 "画图三步：选图型（柱状/直方/折线）→ 加标签标题 → 保存。"),
]

DEMO = [
("md", "【教学提示】先问“比较类别大小该用什么图”，再画柱状图；再问“看一列成绩的分布该用什么图”，画直方图，并让学生改 bins 观察形状变化。"),
("code", """# 【教师演示】用真实数据画三张图，并解释每张图回答什么问题
import pandas as pd
sales = pd.read_csv('data/day06_sales.csv')
fig, axes = plt.subplots(1, 3, figsize=(12, 3))
axes[0].bar(sales['city'], sales['amount'])
axes[0].set_title('哪个城市卖得多（柱状图）')
axes[1].hist(sales['amount'], bins=12)
axes[1].set_title('订单金额的分布（直方图）')
monthly = sales.groupby('month')['amount'].sum()
axes[2].plot(monthly.index.tolist(), monthly.values, marker='o')
axes[2].set_title('按月变化趋势（折线图）')
fig.tight_layout()
fig.savefig('day06_teacher_demo.png')
plt.show()
import os
print('已保存:', os.path.exists('day06_teacher_demo.png'))"""),
]

FILL_FN = [
("md", "# 03 函数名填空\n" + NOTE + "\n\n只缺 **函数名或方法名**。数据 `data/day06_sales.csv`（列：city, category, month, amount）。"
 "先运行下面的字体设置单元格。"),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
# <1> 画柱状图比较各城市金额（函数名填空）
by_city = sales.groupby('city')['amount'].sum()
plt.figure(figsize=(6, 3))
plt.⦇bar⦈(by_city.index.tolist(), by_city.values)
plt.show()"""),
("code", """# <2> 给图形加上 x 轴标签（方法名填空）
plt.⦇xlabel⦈('城市')
# <3> 加标题（函数名填空）
plt.⦇title⦈('各城市对比')
# <4> 把当前图形保存成文件（函数名填空）
plt.⦇savefig⦈('day06_ex1.png')
plt.show()
import os
print('文件存在:', os.path.exists('day06_ex1.png'))"""),
("code", """# <5> 画金额分布直方图（函数名填空）
plt.figure(figsize=(6, 3))
plt.⦇hist⦈(sales['amount'], bins=10)
plt.show()
# <6> 画按月趋势折线图（函数名填空）
monthly = sales.groupby('month')['amount'].sum()
plt.figure(figsize=(6, 3))
plt.⦇plot⦈(monthly.index.tolist(), monthly.values)
plt.show()"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n函数名已给出，只缺 **参数或取值**。数据 `data/day06_sales.csv`。"),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
# <1> 新建画布并指定大小（填写 figsize 参数）
plt.figure(figsize=⦃(6, 3)⦄)
plt.bar(sales['city'].head(8), sales['amount'].head(8))
plt.show()"""),
("code", """# <2> 直方图分成 12 组（填写 bins 参数）
plt.figure(figsize=(6, 3))
plt.hist(sales['amount'], bins=⦃12⦄)
plt.show()
# <3> x 轴刻度文字旋转 45 度（填写旋转角度参数）
plt.figure(figsize=(6, 3))
plt.bar(sales['city'], sales['amount'])
plt.xticks(rotation=⦃45⦄)
plt.show()"""),
("code", """# <4> 打开网格（填写参数值 True）
plt.figure(figsize=(6, 3))
monthly = sales.groupby('month')['amount'].sum()
plt.plot(monthly.index.tolist(), monthly.values, marker=⦃'o'⦄)
plt.grid(⦃True⦄)
plt.show()
# <5> 保存成 png 文件（填写文件名参数）
plt.savefig(⦃'day06_ex2.png'⦄)
import os
print('文件存在:', os.path.exists('day06_ex2.png'))"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n补出 **完整的绘图语句**。数据 `data/day06_sales.csv`。"),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
# <1> 按品类汇总金额，结果为 by_cat
by_cat = ⟦sales.groupby('category')['amount'].sum()⟧
print(by_cat)"""),
("code", """# <2> 画一张比较品类金额的柱状图（含标题）
plt.figure(figsize=(6, 3))
⟦plt.bar(by_cat.index.tolist(), by_cat.values)⟧
plt.title('各品类销售额')
plt.show()"""),
("code", """# <3> 画金额分布直方图，分 10 组并加 x 轴标签
plt.figure(figsize=(6, 3))
⟦plt.hist(sales['amount'], bins=10)⟧
plt.xlabel('订单金额')
plt.show()
# <4> 创建一行两列的子图，结果为 fig, axes
fig, axes = ⟦plt.subplots(1, 2, figsize=(9, 3))⟧
axes[0].hist(sales['amount'], bins=10)
axes[1].bar(by_cat.index.tolist(), by_cat.values)
fig.tight_layout()
plt.show()"""),
("code", """# <5> 把上面这张子图保存成 day06_full.png（一行）
⟦fig.savefig('day06_full.png')⟧
import os
print('已保存:', os.path.exists('day06_full.png'))"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n先运行看报错，再修改。每个块最后的 `assert` 必须通过。"),
("md", "### 错误 1：列名拼错（列名必须与文件完全一致）"),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
plt.figure(figsize=(6, 3))
plt.bar(sales['month'], sales['amout'])     # 少了一个 n
assert len(plt.gca().patches) > 0
plt.show()
print('错误1已修复')"""),
("md", "### 错误 2：x 和 y 长度不一致"),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
plt.figure(figsize=(6, 3))
plt.bar(sales['city'], sales['amount'].head(5))
plt.show()
print('错误2已修复')"""),
("md", "### 错误 3：bins 取值无效"),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
plt.figure(figsize=(6, 3))
plt.hist(sales['amount'], bins=0)
plt.show()
print('错误3已修复')"""),
("md", "### 错误 4：subplots 的返回值用错"),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
fig = plt.subplots(1, 2, figsize=(9, 3))
fig.hist(sales['amount'], bins=10)
plt.show()
print('错误4已修复')"""),
("md", "### 错误 5：图例没有 label"),
("code", """import pandas as pd
""" + PRE + """
trend = pd.read_csv('data/day06_sales.csv').groupby('month')['amount'].sum()
plt.figure(figsize=(6, 3))
plt.plot(trend.index.tolist(), trend.values)
plt.legend()
ax = plt.gca()
assert len(ax.get_legend().get_texts()) >= 1 and ax.get_legend().get_texts()[0].get_text() != ''
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
plt.figure(figsize=(6, 3))
plt.bar(sales['month'], sales['amount'])
assert len(plt.gca().patches) > 0
plt.show()
print('错误1已修复')"""),
("md", ""),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
plt.figure(figsize=(6, 3))
plt.bar(sales['city'].head(5), sales['amount'].head(5))
plt.show()
print('错误2已修复')"""),
("md", ""),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
plt.figure(figsize=(6, 3))
plt.hist(sales['amount'], bins=10)
plt.show()
print('错误3已修复')"""),
("md", ""),
("code", """import pandas as pd
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
fig, axes = plt.subplots(1, 2, figsize=(9, 3))
axes[0].hist(sales['amount'], bins=10)
plt.show()
print('错误4已修复')"""),
("md", ""),
("code", """import pandas as pd
""" + PRE + """
trend = pd.read_csv('data/day06_sales.csv').groupby('month')['amount'].sum()
plt.figure(figsize=(6, 3))
plt.plot(trend.index.tolist(), trend.values, label='月销量')
plt.legend()
ax = plt.gca()
assert len(ax.get_legend().get_texts()) >= 1 and ax.get_legend().get_texts()[0].get_text() != ''
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 用图表回答三个问题\n" + NOTE +
 "\n\n`data/day06_sales.csv`。三张图分别回答：哪个城市卖得多？金额分布是什么样？销量怎么随月份变化？"
 "每张图都必须有标题和坐标轴标签，并保存成 png。"),
("code", """import pandas as pd
import os
""" + PRE + """
sales = pd.read_csv('data/day06_sales.csv')
# <1> 按城市汇总金额，结果为 by_city
by_city = ⟦sales.groupby('city')['amount'].sum()⟧
print(by_city)"""),
("code", """# <2> 画城市对比柱状图，带 x 轴标签与标题，并保存 city.png
plt.figure(figsize=(6, 3))
⟦plt.bar(by_city.index.tolist(), by_city.values)⟧
plt.xlabel('城市')
plt.title('各城市销售额')
plt.savefig('city.png')
assert os.path.exists('city.png')
plt.show()"""),
("code", """# <3> 画金额分布直方图（分 12 组，带标题），保存 hist.png
plt.figure(figsize=(6, 3))
⟦plt.hist(sales['amount'], bins=12)⟧
plt.title('订单金额分布')
plt.savefig('hist.png')
assert os.path.exists('hist.png')
plt.show()"""),
("code", """# <4> 按月份汇总金额，结果为 by_month
by_month = ⟦sales.groupby('month')['amount'].sum()⟧
# <5> 画趋势折线图，带图例（label='销售额'）与网格，保存 trend.png
plt.figure(figsize=(6, 3))
⟦plt.plot(by_month.index.tolist(), by_month.values, marker='o', label='销售额')⟧
plt.legend()
plt.grid(True)
plt.savefig('trend.png')
assert os.path.exists('trend.png')
plt.show()
print('Day06 实训完成')"""),
]

TEST = [
("md", "# 08 限时测试 · Day06（30 分钟）\n" + NOTE + "\n\n补全 6 处，所有 `assert` 通过为合格。数据 `data/day06_scores.csv`（列：class, math, english）。"),
("code", """import pandas as pd
import os
""" + PRE + """
sc = pd.read_csv('data/day06_scores.csv')
# 第1题：画出 math 成绩的直方图（10 组）
plt.figure(figsize=(5, 3))
⟦plt.hist(sc['math'].dropna(), bins=10)⟧
plt.title('数学成绩分布')
# 第2题：保存图片 chart1.png
⟦plt.savefig('chart1.png')⟧
assert os.path.exists('chart1.png')
plt.show()"""),
("code", """# 第3题：统计各班数学平均分，结果为 avg
avg = ⟦sc.groupby('class')['math'].mean()⟧
# 第4题：画班级对比柱状图
plt.figure(figsize=(5, 3))
⟦plt.bar(avg.index.tolist(), avg.values)⟧
plt.title('各班数学平均分')
⟦plt.savefig('chart2.png')⟧
assert os.path.exists('chart2.png')
plt.show()
print('Day06 测试完成')"""),
]


def scores_csv():
    header = "class,math,english"
    rows = []
    for i in range(60):
        cls = "一班" if i % 2 == 0 else "二班"
        math = "" if i % 17 == 0 else str(50 + (i * 13) % 50)
        english = str(45 + (i * 7) % 55)
        rows.append(f"{cls},{math},{english}")
    return "\n".join([header] + rows) + "\n"


def sales_csv():
    header = "order_id,city,category,month,amount"
    cities = ["南京", "苏州", "无锡", "北京"]
    cats = ["图书", "文具", "电子设备", "食品"]
    rows = []
    for i in range(1, 49):
        city = cities[i % 4]
        cat = cats[(i // 4) % 4]
        month = (i % 12) + 1
        amount = round(30 + (i * 23) % 470 + (i % 4) * 55, 1)
        rows.append(f"O{i:03d},{city},{cat},{month},{amount}")
    return "\n".join([header] + rows) + "\n"


DAY = {
    "id": "day06-matplotlib", "module": "module1", "day": 6,
    "title": "Matplotlib 条形图、直方图与折线图", "difficulty": "进阶", "minutes": 240,
    "dest": "模块一专项训练/Day06_Matplotlib",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE,
                  "07_独立实训": PRACTICE, "08_限时测试": TEST},
    "bugfix": (BUGS, FIXED),
    "practice": PRACTICE, "test": TEST,
    "data": {"day06_scores.csv": scores_csv(), "day06_sales.csv": sales_csv()},
    "readme": "# Day06 · Matplotlib 图表\n\n"
              "**今天学什么**：柱状图 bar、直方图 hist、折线图 plot、标签标题、图例、子图 subplots、保存图片 savefig。\n\n"
              "**重要**：每个 Notebook 第一个代码单元格是固定的字体设置（本镜像有中文字体 WenQuanYi Zen Hei），画图前必须先运行它。\n\n"
              "**顺序（约 4 小时）**：01 讲解 → 03 函数名填空 → 04 参数填空 → 05 完整补全 → 06 错误修复 → 07 独立实训（三张图）→ 08 限时测试。\n",
}

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel, "gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
