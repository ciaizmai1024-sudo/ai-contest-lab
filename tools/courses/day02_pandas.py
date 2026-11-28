"""Day02 Pandas course content (学生组模块一专项, 校内功能复刻版). Student + teacher notebooks."""
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from nbkit import build, count_blanks, student_cells, teacher_cells  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REL = os.path.join(ROOT, "curriculum", "releases", "day02-pandas-v1")
TEA = os.path.join(ROOT, "teacher_resources", "day02-pandas-v1")
META = lambda v: {"release": "day02-pandas-v1", "version": v}  # noqa: E731
NOTE = "> 校内功能复刻版·Day02 Pandas。数据为合成教学数据。"

# ---------- 01 讲解 ----------
LESSON = [
("md", "# Day02 · Pandas 基础\n" + NOTE + "\n\n"
 "**学习目标**：理解 Series 与 DataFrame；会读取 CSV；会看 shape、head、info、describe、columns；"
 "会取一列、取多列、取一行。\n\n**学习顺序**：先运行讲解 → 修改参数 → 做 03 填空。"),
("md", "## 1. Series 与 DataFrame\n`Series` 是带标签的一列；`DataFrame` 是由多列组成的表格（像 Excel 的一张表）。"),
("code", """import pandas as pd
s = pd.Series([88, 92, 75], index=['小明', '小红', '小刚'])
print(s)
df = pd.DataFrame({'姓名': ['小明', '小红'], '数学': [88, 92], '英语': [79, 85]})
print(df)"""),
("md", "## 2. 读取 CSV\n`pd.read_csv(路径)` 读取 CSV 文件，第一行作为列名。路径相对于当前 Notebook 所在文件夹。"),
("code", """demo = pd.read_csv('data/day02_students.csv')
print(type(demo))
print(demo.head(2))"""),
("md", "## 3. 形状与前几行\n`df.shape` 返回 (行数, 列数)，注意是**属性**，后面没有括号。`df.head(n)` 看前 n 行，默认 5 行。"),
("code", """print('形状:', demo.shape)
print(demo.head())"""),
("md", "## 4. info 与 describe\n`df.info()` 看每列的类型和非空个数，会直接打印。`df.describe()` 给数值列的计数、平均、标准差、最值与分位数。"),
("code", """demo.info()
print(demo.describe())"""),
("md", "## 5. 取列与取行\n`df['数学']` 取一列（得到 Series）；`df[['数学','英语']]` 取多列；`df.iloc[0]` 按位置取第一行。"),
("code", """print(demo['math'].mean())
print(demo[['math', 'english']].head(3))
print(demo.iloc[0])"""),
("md", "## 小结\n- `shape` 是属性（不加括号）；`head()`、`describe()`、`info()` 是方法（加括号）。\n"
 "- 列名要与文件完全一致，区分大小写。\n- 缺失值在 `info()` 中表现为非空个数少于总行数。"),
]

# ---------- 03 填空 ----------
FILL = [
("md", "# 03 代码填空 · Pandas 读取与探索\n" + NOTE + "\n\n在 `____` 位置补全 Pandas 操作。数据与讲解不同，请先读懂注释。"),
("code", """import pandas as pd
# 补全 <1>：读取 data/day02_students.csv，结果为 df（函数名与路径填空）
df = pd.⟦read_csv('data/day02_students.csv')⟧
# 补全 <2>：打印行数和列数（属性填空，不加括号）
print(df.⟦shape⟧)
# 补全 <3>：打印前 3 行（方法参数填空）
print(df.head(⟦3⟧))"""),
("code", """# 补全 <4>：查看每列的类型和非空个数（方法名填空）
df.⟦info()⟧
# 补全 <5>：查看数值列的统计摘要（方法名填空）
print(df.⟦describe()⟧)
# 补全 <6>：打印所有列名组成的列表 names
names = ⟦df.columns.tolist()⟧
print(names)"""),
("code", """# 补全 <7>：取出 english 这一列，结果为 col（列名填空）
col = df[⟦'english'⟧]
# 补全 <8>：计算 col 的平均分，结果为 avg_en（方法填空）
avg_en = col.⟦mean()⟧
print(round(avg_en, 1))
# 补全 <9>：取出 city 与 class 两列的前 2 行，结果为 part（取多列）
part = df[⟦['city', 'class']⟧].head(2)
print(part)
# 补全 <10>：取第 1 行（按位置），结果为 first
first = df.⟦iloc[0]⟧
print(first)"""),
]

# ---------- 05 错误修复 ----------
BUGFIX = [
("md", "# 05 错误修复 · Pandas\n" + NOTE + "\n\n每个代码块先运行看报错，再修改，直到最后的 `assert` 全部通过。"),
("md", "### 错误 1：列名大小写错误"),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE)
avg = df['Math'].mean()        # 提示：列名以文件为准
assert round(avg, 1) > 0
print('错误1已修复')"""),
("md", "### 错误 2：shape 是属性，不是方法"),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE)
rows, cols = df.shape()        # 提示：shape 后面要不要括号？
assert cols == 6
print('错误2已修复')"""),
("md", "### 错误 3：读取路径错误"),
("code", """import pandas as pd
df = pd.read_csv('day02_students.csv')   # 提示：数据在 data 子文件夹中
assert len(df) == 40
print('错误3已修复')"""),
("md", "### 错误 4：分隔符写错，整张表变成一列"),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE, sep=';')   # 文件是逗号分隔
assert df.shape[1] == 6
print('错误4已修复')"""),
("md", "### 错误 5：忘记调用 mean()"),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE)
m = df['math'].mean             # 提示：这是函数对象还是结果？
assert round(float(m), 1) > 0
print('错误5已修复')"""),
]

BUGFIX_FIXED = [
("md", ""),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE)
avg = df['math'].mean()
assert round(avg, 1) > 0
print('错误1已修复')"""),
("md", ""),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE)
rows, cols = df.shape
assert cols == 6
print('错误2已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day02_students.csv')
assert len(df) == 40
print('错误3已修复')"""),
("md", ""),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE, sep=',')
assert df.shape[1] == 6
print('错误4已修复')"""),
("md", ""),
("code", """import pandas as pd
FILE = 'data/day02_students.csv'
df = pd.read_csv(FILE)
m = df['math'].mean()
assert round(float(m), 1) > 0
print('错误5已修复')"""),
]

# ---------- 06 实训 ----------
PRACTICE = [
("md", "# 06 独立实训 · 学生成绩初步探索\n" + NOTE + "\n\n数据 `data/day02_students.csv` 为 40 名学生的数学、英语成绩及所在班级、城市、用时。"
 "部分成绩和用时为空白。按注释补全，运行后所有 `assert` 必须通过。"),
("code", """import pandas as pd
# 补全 <1>：读取数据，结果为 df
df = ⟦pd.read_csv('data/day02_students.csv')⟧
print('行数与列数:', df.shape[0], df.shape[1])"""),
("code", """# 补全 <2>：统计每一列缺失值个数，结果为 miss（isnull 与 sum）
miss = df.⟦isnull().sum()⟧
print(miss)
assert int(miss['math']) == 2"""),
("code", """# 补全 <3>：数学成绩的平均分（忽略缺失），结果为 m_avg
m_avg = df['math'].⟦mean()⟧
print(round(m_avg, 2))
# 补全 <4>：按数学成绩从高到低排列，取前 3 行，结果为 top3（sort_values 参数填空）
top3 = df.sort_values('math', ascending=⟦False⟧).head(3)
print(top3)"""),
("code", """# 补全 <5>：取出城市为“北京”的学生，结果为 bj（布尔索引）
bj = df[⟦df['city'] == '北京'⟧]
print('北京学生人数:', len(bj))
# 补全 <6>：数学和英语两列的描述统计，结果为 stat
stat = df[['math', 'english']].⟦describe()⟧
print(stat)"""),
]

# ---------- 07 限时测试 ----------
TEST = [
("md", "# 07 限时测试 · Day02（30 分钟）\n" + NOTE + "\n\n在 30 分钟内完成 6 处补全，运行后所有 `assert` 通过为合格。"),
("code", """import pandas as pd
# 第1题：读取 data/day02_students.csv 为 t
t = pd.⟦read_csv('data/day02_students.csv')⟧
# 第2题：返回行数，结果为 nrow（属性填空）
nrow = t.⟦shape[0]⟧
assert nrow == 40"""),
("code", """# 第3题：返回最后 2 行，结果为 tail2（方法名填空）
tail2 = t.⟦tail(2)⟧
assert len(tail2) == 2"""),
("code", """# 第4题：英语成绩的最高分，结果为 emax
emax = t[⟦'english'⟧].max()
print(emax)"""),
("code", """# 第5题：取 class 与 math 两列，结果为 cm（取多列）
cm = t[⟦['class', 'math']⟧]
assert list(cm.columns) == ['class', 'math']"""),
("code", """# 第6题：列名组成的列表，结果为 cols
cols = t.⟦columns.tolist()⟧
assert 'city' in cols
print('Day02 测试完成')"""),
]


def make_data():
    rng = np.random.default_rng(2602)
    n = 40
    math = rng.integers(50, 100, n).astype(float)
    english = rng.integers(50, 100, n).astype(float)
    math[[3, 17]] = np.nan
    cls = rng.choice(["一班", "二班", "三班"], n)
    city = rng.choice(["北京", "南京", "苏州", "无锡"], n, p=[0.3, 0.3, 0.2, 0.2])
    time_min = rng.integers(30, 120, n).astype(float)
    time_min[[5, 22, 30]] = np.nan
    rows = ["student_id,class,math,english,city,time_min"]
    for i in range(n):
        m = "" if np.isnan(math[i]) else str(int(math[i]))
        tm = "" if np.isnan(time_min[i]) else str(int(time_min[i]))
        rows.append(f"S{2601 + i:04d},{cls[i]},{m},{int(english[i])},{city[i]},{tm}")
    return "\n".join(rows) + "\n"


def build_all():
    os.makedirs(os.path.join(REL, "data"), exist_ok=True)
    os.makedirs(os.path.join(TEA, "data"), exist_ok=True)
    csv = os.path.join(REL, "data", "day02_students.csv")
    open(csv, "w", encoding="utf-8").write(make_data())
    shutil.copy(csv, os.path.join(TEA, "data", "day02_students.csv"))

    demo = [("md", "> 【教师版·课堂演示】含教学提示，请勿发给学生。\n\n" + LESSON[0][1])] + LESSON[1:]
    demo += [("md", "【教学提示】问学生：shape 为什么不加括号？请对比 head() 的写法。")]

    student = {"01_知识点讲解.ipynb": LESSON, "03_代码填空.ipynb": FILL, "05_错误修复.ipynb": BUGFIX,
               "06_独立实训.ipynb": PRACTICE, "07_限时测试.ipynb": TEST}
    for name, cells in student.items():
        build(os.path.join(REL, name), student_cells(cells), META("student"))
    teacher = {"02_教师演示.ipynb": demo, "03_填空答案.ipynb": FILL, "05_错误修复答案.ipynb": BUGFIX_FIXED,
               "06_实训参考答案.ipynb": PRACTICE, "07_测试参考答案.ipynb": TEST}
    for name, cells in teacher.items():
        build(os.path.join(TEA, name), teacher_cells(cells), META("teacher"))
    open(os.path.join(REL, "README.md"), "w", encoding="utf-8").write(
        "# Day02 · Pandas 基础（校内功能复刻版）\n\n"
        "**今天学什么**：Series/DataFrame、read_csv、shape、head、info、describe、取列与取行。\n\n"
        "**建议顺序（约 4 小时）**\n1. `01_知识点讲解.ipynb`（40 分钟）\n2. `03_代码填空.ipynb`，补全 9 处（40 分钟）\n"
        "3. `05_错误修复.ipynb`，5 个错误（40 分钟）\n4. `06_独立实训.ipynb`，成绩初步探索（50 分钟）\n"
        "5. `07_限时测试.ipynb`，30 分钟限时测试\n\n数据为合成教学数据。完成后请保存并保留运行输出。\n")
    print("blanks:", {k: count_blanks(v) for k, v in student.items()})


if __name__ == "__main__":
    build_all()
