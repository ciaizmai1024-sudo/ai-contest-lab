"""Day04 布尔索引 / quantile / IQR 异常值 (模块一专项训练, 校内功能复刻版)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day04 布尔索引与异常值。数据为合成教学数据。"

LESSON = [
("md", "# Day04 · 布尔索引与 IQR 异常值\n" + NOTE + "\n\n"
 "**学习目标**：会写条件筛选（布尔索引）、多条件（`&` / `|`）、`isin`；会用 `quantile`、四分位数、"
 "IQR 找出异常值；理解为什么要先删异常值再训练模型。\n\n"
 "**竞赛提示**：官方样题里要用 IQR 删除消费金额的异常值，这一步做错会让后面的模型分数明显变差。"),
("md", "## 1. 布尔索引：一行一行判断\n`df['math'] >= 80` 会得到一列 True/False；把它放进 `df[...]` 就是筛选。"),
("code", """import pandas as pd
df = pd.DataFrame({'name': ['小明', '小红', '小刚', '小丽'], 'math': [88, 55, 72, 91]})
mask = df['math'] >= 80
print(mask)
print(df[mask])"""),
("md", "## 2. 多个条件：必须加括号，用 & 和 |\n不能用 `and` / `or`，也不能省括号。`&` 是“并且”，`|` 是“或者”。"),
("code", """print(df[(df['math'] >= 70) & (df['math'] <= 90)])
print(df[(df['math'] < 60) | (df['math'] > 90)])
print('90 分以上人数:', len(df[df['math'] > 90]))"""),
("md", "## 3. 分位数 quantile\n`df['math'].quantile(0.5)` 是中位数；0.25 是下四分位数 Q1，0.75 是上四分位数 Q3。"),
("code", """print('Q1 =', df['math'].quantile(0.25))
print('中位数 =', df['math'].quantile(0.5))
print('Q3 =', df['math'].quantile(0.75))"""),
("md", "## 4. IQR 找异常值（考试必考）\n`IQR = Q3 - Q1`。通常把小于 `Q1 - 1.5*IQR` 或大于 `Q3 + 1.5*IQR` 的值当成异常值。"),
("code", """q1 = df['math'].quantile(0.25)
q3 = df['math'].quantile(0.75)
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(f'正常范围: {low} ~ {high}')
outliers = df[(df['math'] < low) | (df['math'] > high)]
print('异常值行数:', len(outliers))
print(outliers)"""),
("md", "## 5. 用条件修改数据\n`df.loc[条件, '列名'] = 新值`。下面把不及格的分数改成 0（示例做法，实际项目要说明理由）。"),
("code", """df.loc[df['math'] < 60, 'math'] = 0
print(df)
print('成绩列名:', df.columns.tolist())"""),
("md", "## 小结\n- 筛选：`df[条件]`；多条件：`(条件1) & (条件2)`。\n"
 "- 分位数：`quantile(0.25 / 0.5 / 0.75)`；`IQR = Q3 - Q1`。\n"
 "- 异常值边界：`Q1 - 1.5*IQR`、`Q3 + 1.5*IQR`。\n"
 "- 删除异常值：`df = df[(df['列'] >= low) & (df['列'] <= high)]`，一定要打印删除前后的行数。"),
]

DEMO = [
("md", "【教学提示】先让学生猜 55 是不是异常值，再用 IQR 算出来。强调“异常值不等于错误值”，要写理由。"),
("code", """# 【教师演示】完整走一遍 IQR，并把每一步结果打印出来
import pandas as pd
df = pd.read_csv('data/day04_money.csv')
print('原始行数:', len(df))
lower_q = df['amount'].quantile(0.25)
upper_q = df['amount'].quantile(0.75)
iqr = upper_q - lower_q
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
keep = df[(df['amount'] >= low) & (df['amount'] <= high)]
print(f'Q1={q1} Q3={q3} 边界={low}~{high}')
print('保留行数:', len(keep), '删除行数:', len(df) - len(keep))"""),
]

FILL_FN = [
("md", "# 04 函数名填空\n" + NOTE + "\n\n只缺 **函数名**。数据在 `data/day04_money.csv`（学生班费支出，单位元）。"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
# <1> 取 25% 分位数，结果为 q1
q1 = df['amount'].⦇quantile⦈(0.25)
# <2> 取 75% 分位数，结果为 q3
q3 = df['amount'].⦇quantile⦈(0.75)
print(q1, q3)"""),
("code", """iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
# <3> 按条件保留正常范围内的行（函数名：条件筛选用的方法，用布尔索引也可以）
normal = df.⦇loc⦈[(df['amount'] >= low) & (df['amount'] <= high)]
print('正常行数:', len(normal))
# <4> 统计 amount 列大于 500 的行数（计数函数）
n_big = int(df['amount'].⦇gt⦈(500).sum())
print('超过500元:', n_big)"""),
("code", """# <5> 统计 amount 为负数的记录条数（函数名填空：对 True/False 求和）
n_neg = int((df['amount'] < 0).⦇sum⦈())
print('负数记录:', n_neg)"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n函数名已给出，只缺 **参数或取值**。"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
# <1> 取下四分位数（填写分位数参数）
q1 = df['amount'].quantile(⦃0.25⦄)
# <2> 取上四分位数
q3 = df['amount'].quantile(⦃0.75⦄)
print(q1, q3)"""),
("code", """iqr = q3 - q1
# <3> 写出异常值下界（填写计算式）
low = q1 - ⦃1.5 * iqr⦄
print('下界:', low)
# <4> 保留 amount 在 [low, q3+1.5*iqr] 之间的行（填写两个条件）
keep = df[⦃(df['amount'] >= low) & (df['amount'] <= q3 + 1.5 * iqr)⦄]
print('保留行数:', len(keep))"""),
("code", """# <5> 按 class 列筛选出二班的学生（填写条件）
two = df[⦃df['class'] == '二班'⦄]
print('二班人数:', len(two))
# <6> 取出 amount 排名前 3 的行（填写排序参数）
top3 = df.sort_values('amount', ascending=⦃False⦄).head(3)
print(top3[['name', 'amount']])"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n补出 **完整表达式**。"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
# <1> 计算 IQR，结果为 iqr
iqr = ⟦df['amount'].quantile(0.75) - df['amount'].quantile(0.25)⟧
print(round(iqr, 2))"""),
("code", """# <2> 取 Q1 并写出上界，结果为 q1, high
q1, high = ⟦df['amount'].quantile(0.25), df['amount'].quantile(0.75) + 1.5 * iqr⟧
# <3> 统计异常值（高于上界）的行数，结果为 n_high
n_high = ⟦int((df['amount'] > high).sum())⟧
print('高于上界:', n_high)"""),
("code", """# <4> 只保留正常范围（Q1-1.5*IQR 到 high）内的行，结果为 clean
clean = ⟦df[(df['amount'] >= q1 - 1.5 * iqr) & (df['amount'] <= high)]⟧
print(len(clean))
# <5> 按 amount 从大到小排序后取前 5 行，结果为 big5
big5 = ⟦df.sort_values('amount', ascending=False).head(5)⟧
print(big5['name'].tolist())"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n每个块都必须让最后的 `assert` 通过。"),
("md", "### 错误 1：多条件用 and"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
sel = df[df['amount'] > 100 and df['amount'] < 300]
assert len(sel) > 0
print('错误1已修复')"""),
("md", "### 错误 2：分位数写反，导致上下界颠倒"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
lower_q = df['amount'].quantile(0.75)
upper_q = df['amount'].quantile(0.25)
iqr = q3 - q1
assert iqr > 0
print('错误2已修复')"""),
("md", "### 错误 3：IQR 边界系数用错（把 1.5 写成 0.5），删掉太多行"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
lower_q = df['amount'].quantile(0.25)
upper_q = df['amount'].quantile(0.75)
iqr = upper_q - lower_q
keep = df[(df['amount'] >= lower_q - 0.5 * iqr) & (df['amount'] <= upper_q + 0.5 * iqr)]
assert len(keep) == 30
print('错误3已修复')"""),
("md", "### 错误 4：条件忘记加括号"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
sel = df[df['class'] == '二班' & (df['amount'] > 200)]
assert len(sel) >= 1
print('错误4已修复')"""),
("md", "### 错误 5：把异常值删掉后又覆盖了原变量，却用了错误的比较符号"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
lower_q = df['amount'].quantile(0.25)
upper_q = df['amount'].quantile(0.75)
iqr = upper_q - lower_q
low, high = lower_q - 1.5 * iqr, upper_q + 1.5 * iqr
df = df[(df['amount'] > low) | (df['amount'] < high)]
assert len(df) == 30
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
sel = df[(df['amount'] > 100) & (df['amount'] < 300)]
assert len(sel) > 0
print('错误1已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
lower_q = df['amount'].quantile(0.25)
upper_q = df['amount'].quantile(0.75)
iqr = upper_q - lower_q
assert iqr > 0
print('错误2已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
lower_q = df['amount'].quantile(0.25)
upper_q = df['amount'].quantile(0.75)
iqr = upper_q - lower_q
keep = df[(df['amount'] >= lower_q - 1.5 * iqr) & (df['amount'] <= upper_q + 1.5 * iqr)]
assert len(keep) == 30
print('错误3已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
sel = df[(df['class'] == '二班') & (df['amount'] > 200)]
assert len(sel) >= 1
print('错误4已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
lower_q = df['amount'].quantile(0.25)
upper_q = df['amount'].quantile(0.75)
iqr = upper_q - lower_q
low, high = lower_q - 1.5 * iqr, upper_q + 1.5 * iqr
df = df[(df['amount'] >= low) & (df['amount'] <= high)]
assert len(df) == 30
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 用 IQR 清洗客户消费数据\n" + NOTE +
 "\n\n`data/day04_telco_subset.csv` 是电信客户数据节选（含极端大额的异常值）。按注释补全，`assert` 必须通过。"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_telco_subset.csv')
print('原始行数:', len(df))
# <1> 取 MonthlyCharges 的 Q1 与 Q3，结果为 q1, q3
q1, q3 = ⟦df['MonthlyCharges'].quantile(0.25), df['MonthlyCharges'].quantile(0.75)⟧
print(round(q1, 2), round(q3, 2))"""),
("code", """# <2> 计算 IQR 与上下界，结果为 iqr, low, high
iqr, low, high = ⟦q3 - q1, q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)⟧
print(round(low, 2), round(high, 2))"""),
("code", """# <3> 删除 MonthlyCharges 超出正常范围的行，结果为 clean
clean = ⟦df[(df['MonthlyCharges'] >= low) & (df['MonthlyCharges'] <= high)]⟧
assert len(clean) == 33
print('删除异常值:', len(df) - len(clean))"""),
("code", """# <4> 筛选合同为 Two year 且月费高于中位数的客户，结果为 good
good = ⟦clean[(clean['Contract'] == 'Two year') & (clean['MonthlyCharges'] > clean['MonthlyCharges'].median())]⟧
print('优质客户数:', len(good))
# <5> 统计 churn 为 Yes 的比例（0~1），结果为 rate
rate = ⟦(clean['Churn'] == 'Yes').mean()⟧
print('流失率:', round(rate, 3))"""),
]

TEST = [
("md", "# 08 限时测试 · Day04（30 分钟）\n" + NOTE + "\n\n补全 6 处，所有 `assert` 通过为合格。"),
("code", """import pandas as pd
df = pd.read_csv('data/day04_money.csv')
# 第1题：取出 amount 大于 300 的行，结果为 big
big = ⟦df[df['amount'] > 300]⟧
assert len(big) >= 1
# 第2题：取出二班且 amount 大于等于 100 的行，结果为 sel
sel = ⟦df[(df['class'] == '二班') & (df['amount'] >= 100)]⟧
assert len(sel) >= 1"""),
("code", """# 第3题：取 amount 的中位数，结果为 med
med = ⟦df['amount'].median()⟧
# 第4题：取 Q1 与 Q3，结果为 q1, q3
q1, q3 = ⟦df['amount'].quantile(0.25), df['amount'].quantile(0.75)⟧
assert q1 <= q3"""),
("code", """# 第5题：写出 IQR 异常值上界，结果为 high
high = ⟦q3 + 1.5 * (q3 - q1)⟧
# 第6题：只保留正常范围内的行，结果为 ok
ok = ⟦df[(df['amount'] >= q1 - 1.5 * (q3 - q1)) & (df['amount'] <= high)]⟧
assert len(ok) == 30
print('Day04 测试完成')"""),
]


def money_csv():
    header = "name,class,amount"
    rows = []
    for i in range(30):
        name = f"学生{i+1:02d}"
        cls = "一班" if i % 2 == 0 else "二班"
        amount = round(60 + (i * 17) % 340 + (i % 5) * 12.5, 2)
        rows.append(f"{name},{cls},{amount}")
    rows.append("异常同学甲,一班,2800.00")
    rows.append("异常同学乙,二班,3050.00")
    rows.append("特殊同学丙,一班,-500.00")
    return "\n".join([header] + rows) + "\n"


def telco_subset():
    header = "customerID,tenure,MonthlyCharges,Contract,Churn"
    rows = []
    for i in range(1, 34):
        tenure = (i * 5) % 70
        charge = round(18 + (i * 4.3) % 60, 2)
        contract = ["Month-to-month", "One year", "Two year"][i % 3]
        churn = "Yes" if i % 5 == 0 else "No"
        rows.append(f"T{i:03d},{tenure},{charge},{contract},{churn}")
    for j, big in enumerate([299.99, 355.50]):
        rows.append(f"T9{j:02d},{12 + j},{big},Two year,No")
    return "\n".join([header] + rows) + "\n"


DAY = {
    "id": "day04-boolean-iqr", "module": "module1", "day": 4,
    "title": "布尔索引、分位数与 IQR 异常值", "difficulty": "入门", "minutes": 240,
    "dest": "模块一专项训练/Day04_布尔索引与异常值",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE,
                  "07_独立实训": PRACTICE, "08_限时测试": TEST},
    "bugfix": (BUGS, FIXED),
    "practice": PRACTICE, "test": TEST,
    "data": {"day04_money.csv": money_csv(), "day04_telco_subset.csv": telco_subset()},
    "readme": "# Day04 · 布尔索引与 IQR 异常值\n\n"
              "**今天学什么**：条件筛选、多条件 `&`/`|`、quantile、IQR 上下界、删除异常值。\n\n"
              "**顺序（约 4 小时）**：01 讲解 → 03 函数名填空 → 04 参数填空 → 05 完整补全 → 06 错误修复 → 07 独立实训 → 08 限时测试。\n\n"
              "数据为合成教学数据（含 2 个故意设置的极端大额异常值）。\n",
}

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel, "gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
