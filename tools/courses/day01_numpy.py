"""Day01 NumPy course content (学生组模块一专项, 校内功能复刻版). Builds student + teacher notebooks."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from nbkit import build, count_blanks, student_cells, teacher_cells  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REL = os.path.join(ROOT, "curriculum", "releases", "day01-numpy-v1")
TEA = os.path.join(ROOT, "teacher_resources", "day01-numpy-v1")
META = lambda v: {"release": "day01-numpy-v1", "version": v}  # noqa: E731
NOTE = "> 校内功能复刻版·Day01 NumPy。数据为合成教学数据。"

# ---------- 01 讲解 (student-visible, runnable) ----------
LESSON = [
("md", "# Day01 · NumPy 基础\n" + NOTE + "\n\n"
 "**学习目标**：会创建数组、看懂维度(shape)、会用索引和切片、理解 axis、会做布尔筛选、认识 np.nan、会用 np.argsort。\n\n"
 "**学习顺序**：先看小例子 → 运行 → 修改参数观察变化 → 去做 03 填空。"),
("md", "## 1. 数组是什么\n数组是一排同类型的数。`np.array` 把列表变成数组；`dtype` 是数据类型，`shape` 是形状，`ndim` 是维数，`size` 是元素个数。"),
("code", """import numpy as np
a = np.array([3, 8, 1, 6])
print('a =', a)
print('dtype:', a.dtype, '| shape:', a.shape, '| ndim:', a.ndim, '| size:', a.size)"""),
("md", "## 2. 常用创建函数\n`np.zeros(n)` 全 0；`np.ones((行,列))` 全 1；`np.arange(起点,终点,步长)` 等差；`np.linspace(起点,终点,个数)` 等分。注意 arange 不包含终点。"),
("code", """print(np.zeros(3))
print(np.ones((2, 2)))
print(np.arange(0, 10, 2))      # 0,2,4,6,8 (不含 10)
print(np.linspace(0, 1, 5))     # 5 个等分点 (含两端)"""),
("md", "## 3. 二维数组与 shape\n`shape=(2,3)` 表示 2 行 3 列。`reshape` 只改变形状，不改变元素。"),
("code", """m = np.array([[1, 2, 3],
              [4, 5, 6]])
print('shape:', m.shape)
print(m.reshape(3, 2))"""),
("md", "## 4. 索引与切片\n一维：`a[0]` 第一个，`a[-1]` 最后一个，`a[1:3]` 取下标 1 和 2（不含 3）。\n"
 "二维：`m[行, 列]`；`m[1, :]` 第 2 行全部；`m[:, 1]` 第 2 列全部。下标从 0 开始。"),
("code", """print(a[0], a[-1], a[1:3])
print(m[0, 2], m[1, :], m[:, 1])"""),
("md", "## 5. axis（轴）\n`axis=0` 表示沿行方向压缩，结果是每一列的结果；`axis=1` 沿列方向压缩，结果是每一行的结果。\n"
 "记法：**axis=0 → 列汇总，axis=1 → 行汇总**。"),
("code", """print('按列求和 axis=0:', m.sum(axis=0))
print('按行求和 axis=1:', m.sum(axis=1))"""),
("md", "## 6. 布尔索引\n`a > 4` 得到 True/False 数组；把它放进方括号，只取 True 的元素。多个条件要用 `&`(且) `|`(或)，并且每个条件加括号。"),
("code", """print(a > 4)
print(a[a > 4])
print(a[(a > 2) & (a < 8)])"""),
("md", "## 7. np.nan 缺失值\n`np.nan` 表示缺失。`np.isnan(x)` 判断是否为缺失。**不能用 `x == np.nan` 判断**，因为 nan 与任何值都不相等。"),
("code", """x = np.array([1.0, np.nan, 3.0])
print('是否缺失:', np.isnan(x))
print('缺失个数:', np.isnan(x).sum())
print('错误写法 x == np.nan:', x == np.nan)
print('忽略 nan 的平均值:', np.nanmean(x))"""),
("md", "## 8. np.argsort 与排序\n`np.sort(v)` 返回排好序的值；`np.argsort(v)` 返回排序后各元素在原数组中的**下标**。"),
("code", """v = np.array([30, 10, 20])
print('排序后的值:', np.sort(v))
print('排序的下标:', np.argsort(v))
print('用下标取值:', v[np.argsort(v)])"""),
("md", "## 小结\n- `shape` 看形状，`axis` 决定汇总方向。\n- 布尔索引是筛选的核心工具。\n- 判断缺失用 `np.isnan`，不要用 `==`。\n- `argsort` 给出排序的位置，常用于取前几名。"),
]

# ---------- 03 填空 (blanks; data different from the lesson) ----------
FILL = [
("md", "# 03 代码填空 · NumPy\n" + NOTE + "\n\n每个 `____` 位置补全一个 NumPy 操作，数据与讲解不同。运行后检查输出。"),
("code", """import numpy as np
# 补全 <1>：用列表 [5, 2, 9, 4] 创建一维数组 arr（函数名填空）
arr = np.⟦array([5, 2, 9, 4])⟧
# 补全 <2>：打印 arr 的形状（属性填空）
print(⟦arr.shape⟧)
# 补全 <3>：创建 3 行 4 列的全 0 数组 z（函数与参数填空）
z = np.⟦zeros((3, 4))⟧
# 补全 <4>：在 0 到 1 之间等分 5 个点，结果为 pts（参数填空）
pts = np.linspace(0, 1, ⟦5⟧)
# 补全 <5>：创建二维数组 m = [[1, 2], [3, 4], [5, 6]]
m = ⟦np.array([[1, 2], [3, 4], [5, 6]])⟧
# 补全 <6>：按列求和，结果为 col_sum（axis 参数填空）
col_sum = m.sum(axis=⟦0⟧)"""),
("code", """# 补全 <7>：选出 arr 中大于 4 的元素，结果为 big（布尔索引）
big = arr[⟦arr > 4⟧]
print(big)
# 补全 <8>：统计 x 中缺失值的个数 cnt
x = np.array([1.0, np.nan, 2.0, np.nan])
cnt = ⟦np.isnan(x).sum()⟧
print(cnt)
# 补全 <9>：返回 arr 从小到大排序的下标 order
order = np.⟦argsort(arr)⟧
print(order)"""),
]

# ---------- 05 错误修复 (each cell fails as written; asserts show the expected result) ----------
BUGFIX = [
("md", "# 05 错误修复 · NumPy\n" + NOTE + "\n\n下面 5 个代码块各有一个错误。每个代码块**先运行看报错**，再修改代码，直到最后的 `assert` 全部通过。"),
("md", "### 错误 1：索引越界"),
("code", """import numpy as np
a = np.array([4, 5, 6])
last = a[3]          # 提示：最后一个元素的下标是多少？
assert last == 6
print('错误1已修复')"""),
("md", "### 错误 2：布尔条件组合"),
("code", """import numpy as np
a = np.array([1, 3, 5, 7])
sel = a[(a > 2) and (a < 6)]   # 提示：多个条件应使用哪个运算符？
assert list(sel) == [3, 5]
print('错误2已修复')"""),
("md", "### 错误 3：axis 方向写反"),
("code", """import numpy as np
m = np.array([[1, 2, 3], [4, 5, 6]])
col = m.sum(axis=1)            # 目标：每一列的和 [5, 7, 9]
assert list(col) == [5, 7, 9]
print('错误3已修复')"""),
("md", "### 错误 4：用 == 判断缺失值"),
("code", """import numpy as np
x = np.array([1.0, np.nan, 2.0])
cnt = (x == np.nan).sum()      # 目标：缺失值个数为 1
assert cnt == 1
print('错误4已修复')"""),
("md", "### 错误 5：把 argsort 当成排序结果"),
("code", """import numpy as np
vals = np.array([3, 1, 2])
sorted_vals = np.argsort(vals)  # 目标：排好序的值 [1, 2, 3]
assert list(sorted_vals) == [1, 2, 3]
print('错误5已修复')"""),
]

# Fixed versions (teacher only). Same cell order; each fixed cell must pass its asserts.
BUGFIX_FIXED = [
("md", ""),
("md", ""),
("code", """import numpy as np
a = np.array([4, 5, 6])
last = a[-1]
assert last == 6
print('错误1已修复')"""),
("md", ""),
("code", """import numpy as np
a = np.array([1, 3, 5, 7])
sel = a[(a > 2) & (a < 6)]
assert list(sel) == [3, 5]
print('错误2已修复')"""),
("md", ""),
("code", """import numpy as np
m = np.array([[1, 2, 3], [4, 5, 6]])
col = m.sum(axis=0)
assert list(col) == [5, 7, 9]
print('错误3已修复')"""),
("md", ""),
("code", """import numpy as np
x = np.array([1.0, np.nan, 2.0])
cnt = np.isnan(x).sum()
assert cnt == 1
print('错误4已修复')"""),
("md", ""),
("code", """import numpy as np
vals = np.array([3, 1, 2])
sorted_vals = np.sort(vals)
assert list(sorted_vals) == [1, 2, 3]
print('错误5已修复')"""),
]

# ---------- 06 独立实训 (data file) ----------
rng = np.random.default_rng(20260)
scores = rng.integers(55, 100, size=(12, 3)).astype(float)
scores[2, 1] = np.nan
scores[7, 0] = np.nan
scores[10, 2] = np.nan
DATA_NAMES = ["语文", "数学", "英语"]
PRACTICE = [
("md", "# 06 独立实训 · 班级成绩小分析\n" + NOTE + "\n\n数据文件 `data/day01_scores.csv` 有 12 名学生三门成绩，部分成绩缺失（空白）。\n"
 "按注释完成：读取、统计缺失、按列求平均、筛选高分、排名。**完成后运行，所有 `assert` 必须通过。**"),
("code", """import numpy as np
# 补全 <1>：读取数据（跳过第一行表头，逗号分隔，缺失值为空白）得到数组 s
s = np.genfromtxt(⟦'data/day01_scores.csv', delimiter=',', skip_header=1⟧)
print(s.shape)"""),
("code", """# 补全 <2>：统计每一列缺失值个数，结果为 miss（沿行方向汇总，axis=0）
miss = ⟦np.isnan(s).sum(axis=0)⟧
print(miss)
# 补全 <3>：每门课的平均分（忽略缺失），结果为 avg
avg = ⟦np.nanmean(s, axis=0)⟧
print(avg)
assert list(miss) == [1, 1, 1]"""),
("code", """# 补全 <4>：找出数学(第2列)大于等于 80 的学生行，结果为 good（布尔索引）
good = s[⟦s[:, 1] >= 80⟧]
print('数学>=80 的人数:', len(good))
# 补全 <5>：按数学成绩从高到低排列下标，结果为 rank（argsort 并取反）
rank = np.argsort(np.nan_to_num(s[:, 1], nan=-1))⟦[::-1]⟧
print(rank)
assert len(good) == int((np.nan_to_num(s[:, 1], nan=-1) >= 80).sum())"""),
]

# ---------- 07 限时测试 (30 min, blanks, no hints beyond the question) ----------
TEST = [
("md", "# 07 限时测试 · Day01（30 分钟）\n" + NOTE + "\n\n请在 30 分钟内完成下列 6 处代码补全，运行后所有 `assert` 通过即为合格。不得查看他人答案。"),
("code", """import numpy as np
# 第1题：创建 2 行 5 列全 1 的数组 o
o = np.⟦ones((2, 5))⟧
# 第2题：取二维数组 q 的第 3 行（下标从 0 开始的第 2 行）所有元素，结果为 r
q = np.arange(12).reshape(3, 4)
r = q⟦[2, :]⟧
assert list(r) == [8, 9, 10, 11]"""),
("code", """# 第3题：统计数组 w 中大于 10 的元素个数 k
w = np.array([5, 12, 30, 8, 11])
k = ⟦(w > 10).sum()⟧
assert k == 3"""),
("code", """# 第4题：按列（axis=0）求最大值，结果为 cmax
g = np.array([[1, 9], [7, 2]])
cmax = g.⟦max(axis=0)⟧
assert list(cmax) == [7, 9]"""),
("code", """# 第5题：找出 t 中不是缺失值的元素，结果为 valid
t = np.array([2.0, np.nan, 5.0])
valid = t[⟦~np.isnan(t)⟧]
assert list(valid) == [2.0, 5.0]"""),
("code", """# 第6题：返回 u 从大到小排列的下标，结果为 desc
u = np.array([4, 9, 1])
desc = np.⟦argsort(u)[::-1]⟧
assert list(desc) == [1, 0, 2]
print('Day01 测试完成')"""),
]


DEMO_NOTES = {
    "# Day01": "【教学提示】先用 3 分钟演示 shape：让学生预测 (2,3) 与 (3,2) 的区别，再运行验证。",
    "## 5. axis": "【教学提示】用手算的小表格说明 axis=0 是“竖着压”，结果按列出现；这是最容易混淆的点。",
    "## 7. np.nan": "【教学提示】故意运行 `x == np.nan`，让学生看到全部 False，再讲 np.isnan。",
    "## 8. np.argsort": "【教学提示】问学生：如果要选出成绩前三名的名字，应先用 argsort 还是 sort？",
}


def demo_cells():
    out = []
    for kind, text in LESSON:
        if kind == "md":
            out.append(("md", "> 【教师版·课堂演示】本页含教学提示，请勿发给学生。\n\n" + text
                        if text.startswith("# Day01") else text))
            for key, note in DEMO_NOTES.items():
                if text.startswith(key):
                    out.append(("md", note))
        else:
            out.append((kind, text))
    return out


def build_all():
    os.makedirs(os.path.join(REL, "data"), exist_ok=True)
    os.makedirs(os.path.join(TEA, "data"), exist_ok=True)
    csv = os.path.join(REL, "data", "day01_scores.csv")
    header = ",".join(DATA_NAMES)
    lines = [header] + [",".join("" if np.isnan(v) else str(int(v)) for v in row) for row in scores]
    open(csv, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    import shutil
    shutil.copy(csv, os.path.join(TEA, "data", "day01_scores.csv"))

    student = {
        "01_知识点讲解.ipynb": LESSON, "03_代码填空.ipynb": FILL, "05_错误修复.ipynb": BUGFIX,
        "06_独立实训.ipynb": PRACTICE, "07_限时测试.ipynb": TEST,
    }
    for name, cells in student.items():
        build(os.path.join(REL, name), student_cells(cells), META("student"))
    teacher = {
        "03_填空答案.ipynb": FILL, "05_错误修复答案.ipynb": BUGFIX_FIXED,
        "06_实训参考答案.ipynb": PRACTICE, "07_测试参考答案.ipynb": TEST,
    }
    for name, cells in teacher.items():
        build(os.path.join(TEA, name), teacher_cells(cells), META("teacher"))
    build(os.path.join(TEA, "02_教师演示.ipynb"), teacher_cells(demo_cells()), META("teacher"))
    open(os.path.join(REL, "README.md"), "w", encoding="utf-8").write(
        "# Day01 · NumPy 基础（校内功能复刻版）\n\n"
        "**今天学什么**：数组与 shape、索引切片、axis、布尔筛选、np.nan、np.argsort。\n\n"
        "**建议顺序（约 4 小时）**\n"
        "1. `01_知识点讲解.ipynb`：逐格运行，修改参数观察变化（40 分钟）。\n"
        "2. `03_代码填空.ipynb`：补全 9 处（40 分钟）。\n"
        "3. `05_错误修复.ipynb`：5 个错误，先运行看报错再修改（40 分钟）。\n"
        "4. `06_独立实训.ipynb`：读取 `data/day01_scores.csv` 做班级分析（50 分钟）。\n"
        "5. `07_限时测试.ipynb`：30 分钟限时测试，不看讲解。\n\n"
        "数据为合成教学数据，仅用于练习。完成后请保存（Ctrl+S）并保留运行输出。\n")
    print("blanks per student file:", {k: count_blanks(v) for k, v in student.items()})


if __name__ == "__main__":
    build_all()
