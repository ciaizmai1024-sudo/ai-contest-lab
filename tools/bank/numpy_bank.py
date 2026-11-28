"""题库 · NumPy 25 题 (对应 Day01)."""
from common import PRE, q

Q = [
q("np-01", 1, "NumPy/创建数组", "output", PRE + """
import numpy as np
a = np.array([1, 2, 3])
print(a.tolist())""", "[1, 2, 3]", why="np.array 把 Python 列表变成数组"),
q("np-02", 1, "NumPy/创建数组", "blank", PRE + """
import numpy as np
a = np.____(3, 6)          # 创建 [3,4,5] 这样的整数序列
print(a.tolist())""", "arange", expected="[3, 4, 5]", accepted=["arange"], why="arange(起点, 终点) 不含终点"),
q("np-03", 1, "NumPy/创建数组", "output", PRE + """
import numpy as np
print(np.zeros(4).tolist())""", "[0.0, 0.0, 0.0, 0.0]", why="zeros 默认是 float"),
q("np-04", 1, "NumPy/创建数组", "output", PRE + """
import numpy as np
print(np.ones((2, 2)).sum())""", "4.0", why="2x2 全 1 矩阵的和"),
q("np-05", 1, "NumPy/创建数组", "blank", PRE + """
import numpy as np
a = np.____(0, 1, 5)       # 5 个等间距的点, 含两端
print(a.tolist())""", "linspace", expected="[0.0, 0.25, 0.5, 0.75, 1.0]", accepted=["linspace"],
  why="linspace(起, 止, 个数) 含两端, 与 arange 不同"),
q("np-06", 1, "NumPy/形状", "output", PRE + """
import numpy as np
a = np.arange(6).reshape(2, 3)
print(list(a.shape))""", "[2, 3]", why="shape 是 (行, 列)"),
q("np-07", 1, "NumPy/形状", "blank", PRE + """
import numpy as np
a = np.arange(6).____(3, 2)
print(a.tolist())""", "reshape", expected="[[0, 1], [2, 3], [4, 5]]", accepted=["reshape"],
  why="reshape 按行优先重排"),
q("np-08", 1, "NumPy/形状", "output", PRE + """
import numpy as np
a = np.arange(12).reshape(3, 4)
print(a.ndim, a.size)""", "2 12", why="ndim 维数, size 元素总数"),
q("np-09", 1, "NumPy/索引切片", "output", PRE + """
import numpy as np
a = np.arange(10)
print(a[3:7].tolist())""", "[3, 4, 5, 6]", why="切片不含右端点"),
q("np-10", 1, "NumPy/索引切片", "output", PRE + """
import numpy as np
a = np.arange(10)
print(int(a[-1]))""", "9", why="负下标从末尾数"),
q("np-11", 1, "NumPy/索引切片", "blank", PRE + """
import numpy as np
a = np.arange(10)
print(a[::____].tolist())   # 取所有偶数下标的元素
# 期望 [0, 2, 4, 6, 8]""", "2", expected="[0, 2, 4, 6, 8]", accepted=["2"], why="a[起点:终点:步长]"),
q("np-12", 1, "NumPy/二维索引", "output", PRE + """
import numpy as np
m = np.arange(6).reshape(2, 3)
print(int(m[1, 2]))""", "5", why="先rows后cols"),
q("np-13", 1, "NumPy/二维索引", "output", PRE + """
import numpy as np
m = np.arange(6).reshape(2, 3)
print(m[:, 1].tolist())""", "[1, 4]", why=": 表示该维度全选"),
q("np-14", 1, "NumPy/二维索引", "blank", PRE + """
import numpy as np
m = np.arange(6).reshape(2, 3)
print(m[____].tolist())     # 取第 0 行
# 期望 [0, 1, 2]""", "0", expected="[0, 1, 2]", accepted=["0", "0, :", ":, 0"] and ["0", "0, :"],
  why="二维数组第一个下标是行"),
q("np-15", 1, "NumPy/布尔索引", "output", PRE + """
import numpy as np
a = np.array([12, 3, 25, 8])
print(a[a > 10].tolist())""", "[12, 25]", why="布尔数组筛选, 等价于条件过滤"),
q("np-16", 1, "NumPy/布尔索引", "output", PRE + """
import numpy as np
a = np.array([12, 3, 25, 8])
print(int((a > 10).sum()))""", "2", why="True 记 1, 求和即个数"),
q("np-17", 1, "NumPy/布尔索引", "blank", PRE + """
import numpy as np
a = np.array([5, 20, 30])
a[a ____] = 0               # 只把大于 15 的元素改成 0
print(a.tolist())""", "> 15", expected="[5, 0, 0]", accepted=["> 15", ">= 16"], why="布尔索引可以配合赋值"),
q("np-18", 1, "NumPy/统计", "output", PRE + """
import numpy as np
a = np.array([2, 4, 6, 8])
print(float(a.mean()))""", "5.0", why="算术平均"),
q("np-19", 1, "NumPy/统计", "output", PRE + """
import numpy as np
a = np.array([2, 8, 4])
print(int(a.max()), int(a.min()), float(a.std()))""", "8 2 2.494438257849294", why="标准差(总体)"),
q("np-20", 1, "NumPy/统计", "blank", PRE + """
import numpy as np
a = np.array([10, 20, 30, 40])
print(float(np.____(a)))""", "mean", expected="25.0", accepted=["mean", "average"], why="np.mean(a)"),
q("np-21", 1, "NumPy/轴方向", "output", PRE + """
import numpy as np
m = np.array([[1, 2], [3, 4]])
print(m.sum(axis=0).tolist())""", "[4, 6]", why="axis=0 沿行方向(每列求和)"),
q("np-22", 1, "NumPy/轴方向", "output", PRE + """
import numpy as np
m = np.array([[1, 2], [3, 4]])
print(m.sum(axis=1).tolist())""", "[3, 7]", why="axis=1 沿列方向(每行求和)"),
q("np-23", 1, "NumPy/排序与聚合", "output", PRE + """
import numpy as np
a = np.array([30, 10, 20])
print(np.sort(a).tolist())""", "[10, 20, 30]", why="sort 返回排好序的新数组"),
q("np-24", 1, "NumPy/排序与聚合", "blank", PRE + """
import numpy as np
a = np.array([30, 10, 20])
idx = np.argsort(____)      # 从大到小排序时用到的下标(默认从小到大)
print(idx.tolist())""", "a", expected="[1, 2, 0]", accepted=["a"], why="argsort 返回下标, 不是排好序的值"),
q("np-25", 1, "NumPy/综合", "blank", PRE + """
import numpy as np
score = np.array([55, 78, 43, 90, 61])
pass_cnt = int((score ____).sum())
assert pass_cnt == 3
print('及格人数:', pass_cnt)""", ">= 60", expected="及格人数: 3",
  accepted=[">= 60", "> 59", ">=60"], why="布尔索引 + sum 统计个数, 是竞赛里最常见的写法"),
]
