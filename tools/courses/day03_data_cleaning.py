"""Day03 数据质量分析与数据清洗 (模块一专项训练, 校内功能复刻版)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day03 数据清洗。所有数据都是合成教学数据。"

LESSON = [
("md", "# Day03 · 数据质量分析与清洗\n" + NOTE + "\n\n"
 "**学习目标**：找出缺失值、空字符串、重复行和错误类型；会用 isnull、sum、replace、to_numeric、"
 "fillna、dropna、drop、astype、drop_duplicates 清理数据。\n\n"
 "**为什么重要**：竞赛样题里第一步就是清洗数据。清洗做错，后面的图表和模型全都错。"),
("md", "## 1. 先看数据长什么样\n最小示例：3 名学生成绩，注意 `math` 列里有空值。"),
("code", """import pandas as pd
df = pd.DataFrame({'name': ['小明', '小红', '小刚'], 'math': [88, None, 75]})
print(df)
print(df.isnull())"""),
("md", "## 2. 缺失值有几个\n`df.isnull()` 逐格判断是否为缺失；`df.isnull().sum()` 按列统计个数。"
 "读取 CSV 时，空白字段会自动变成 NaN（缺失值）。"),
("code", """print(df.isnull().sum())
print('总缺失个数:', int(df.isnull().sum().sum()))"""),
("md", "## 3. 最危险的陷阱：文本缺失不是 NaN\n下面的 `math` 列写的是 `N/A`（文本），"
 "它**不是** NaN，所以 `isnull()` 查不出来，但计算平均分时一定会报错。"),
("code", """raw = pd.DataFrame({'name': ['甲', '乙', '丙'], 'math': ['88', '缺考', '75']})
print('isnull 统计:', raw.isnull().sum().tolist())
try:
    print(raw['math'].mean())          # 文本列不能求平均
except TypeError as e:
    print('报错:', type(e).__name__)"""),
("md", "## 4. 把文本变成数字\n`pd.to_numeric(列, errors='coerce')`：能转的转成数字，转不了就变成 NaN。"
 "先 `replace('', np.nan)` 把空字符串变成真正的缺失值，再统计。"),
("code", """import numpy as np
clean = raw.copy()
clean['math'] = clean['math'].replace('缺考', np.nan)
clean['math'] = pd.to_numeric(clean['math'], errors='coerce')
print(clean)
print('缺失个数:', int(clean['math'].isnull().sum()))
print('平均分:', clean['math'].mean())"""),
("md", "## 5. 处理缺失值的三种做法\n"
 "1. `df.dropna(subset=['math'])`：删掉数学成绩缺失的行（最常用）。\n"
 "2. `df['math'].fillna(df['math'].mean())`：用平均分填空。\n"
 "3. `df.drop(columns=['无用列'])`：删掉整列。\n"
 "注意 `dropna()` 默认会删掉**任何**一列有缺失的行，可能一下删掉很多，所以要写 `subset=`。"),
("code", """print('原行数:', len(clean))
print('删除缺失后:', len(clean.dropna(subset=['math'])))
tmp = clean.copy()
tmp['math'] = tmp['math'].fillna(tmp['math'].mean())
print('填空后的平均分:', tmp['math'].mean())
print(tmp.head(2))"""),
("md", "## 6. 重复行与列类型\n`df.duplicated().sum()` 统计完全相同的行；`df.drop_duplicates(subset=['name'])` 保留第一条。"
 "`astype(int)` 强制转换类型，但转换前必须先处理缺失值，否则会报错。"),
("code", """dup = pd.DataFrame({'name': ['甲', '甲', '丙'], 'math': [88, 88, 75]})
print('重复行数:', int(dup.duplicated().sum()))
print(dup.drop_duplicates(subset=['name']))
ok = clean.dropna(subset=['math'])
print('转成整数列:', ok['math'].astype(int).tolist())"""),
("md", "## 小结（清洗顺序，考试就按这个做）\n"
 "1. `shape` + `info()` + `isnull().sum()` 先看问题；\n"
 "2. 空字符串 → `replace` → `to_numeric(errors='coerce')`；\n"
 "3. 再决定 `dropna(subset=...)` 或 `fillna(...)`；\n"
 "4. 删掉不需要的列 `drop(columns=...)`；\n"
 "5. 检查重复行 `drop_duplicates`；\n"
 "6. 最后 `astype` 调整类型。\n"
 "每一步都要打印行数，确认没有把数据删光。"),
]

DEMO = [
("md", "【教学提示】先问学生：`isnull()` 全是 0，是不是就没有缺失？再运行第 3 个单元格，让学生看到空字符串的陷阱。"),
("code", """# 【教师演示】清洗后再核对一次结果，让学生看到"每一步都要打印行数"
import pandas as pd
raw = pd.read_csv('data/day03_scores.csv')
print('清洗前行数:', raw.shape[0])
raw['math'] = raw['math'].replace('', pd.NA)
raw['math'] = pd.to_numeric(raw['math'], errors='coerce')
print('缺失个数:', int(raw['math'].isnull().sum()))
cleaned = raw.dropna(subset=['math'])
print('清洗后行数:', cleaned.shape[0])
print('数学平均分:', round(cleaned['math'].mean(), 2))"""),
]

FILL_FN = [
("md", "# 03 函数名填空\n" + NOTE + "\n\n每个空只缺 **函数名（或方法名）**，参数已经写好。数据在 `data/day03_scores.csv`。"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
# <1> 统计每一列的缺失个数（提示：判断缺失的函数名）
miss = df.⦇isnull⦈().sum()
print(miss)"""),
("code", """# <2> 把 english 列里的文本 '缺考' 换成缺失值（函数名填空）
df['english'] = df['english'].⦇replace⦈('缺考', pd.NA)
# <3> 删除 english 缺失的行（函数名填空）
kept = df.⦇dropna⦈(subset=['english'])
print('保留行数:', len(kept))"""),
("code", """# <4> 用中位数填补缺失（函数名填空之一：填补）
df2 = df.copy()
df2['math'] = df2['math'].⦇fillna⦈(df2['math'].median())
# <5> 删除 name 重复的记录（函数名填空）
uniq = df2.⦇drop_duplicates⦈(subset=['name'])
print('去重后行数:', len(uniq))
# <6> 把 math 列转成整数类型（方法名填空）
df2['math'] = df2['math'].⦇astype⦈(int)
print(df2['math'].tolist()[:3])"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n函数名已经写好，只缺 **参数或关键参数取值**。"),
("code", """import pandas as pd
import numpy as np
df = pd.read_csv('data/day03_scores.csv')
# <1> 只删除 math 列缺失的行（填写 subset 参数）
kept = df.dropna(subset=⦃['math']⦄)
print(len(kept))"""),
("code", """# <2> 把 english 列的文本 '缺考' 换成缺失值（填写被替换的值）
df['english'] = df['english'].replace(⦃'缺考'⦄, np.nan)
# <3> 把文本列转成数字，转不了就变成缺失（填写错误处理参数）
df['english'] = pd.to_numeric(df['english'], errors=⦃'coerce'⦄)
print(df['english'].isnull().sum())"""),
("code", """# <4> 删除 id 这一整列（填写列名参数）
df = df.drop(columns=⦃['id']⦄)
print(df.columns.tolist())
# <5> 用均值填补 math（填写填补的值）
df['math'] = df['math'].fillna(df['math'].⦃mean()⦄)
# <6> 按 class 列去重，保留第一条（填写关键参数取值）
first = df.drop_duplicates(subset=['class'], keep=⦃'first'⦄)
print(len(first))"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n在 `____` 处补出**完整的表达式**。"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
# <1> 统计每列缺失个数，结果为 miss
miss = ⟦df.isnull().sum()⟧
print(miss)"""),
("code", """# <2> 去掉 chinese 列里的“分”字（一行完成）
df['chinese'] = ⟦df['chinese'].str.replace('分', '', regex=False)⟧
# <3> 把 chinese 转成数字（转不了变缺失）并统计缺失个数，结果为 n_missing
n_missing = ⟦int(pd.to_numeric(df['chinese'], errors='coerce').isnull().sum())⟧
print(n_missing)"""),
("code", """# <4> 只保留 math 和 english 都不缺失的行，结果为 good
good = ⟦df.dropna(subset=['math', 'english'])⟧
print(len(good))
# <5> 用 math 的中位数填补缺失，结果为 filled
filled = ⟦df['math'].fillna(df['math'].median())⟧
print(round(filled.mean(), 2))"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n先运行看报错或错误结果，再修改，最后的 `assert` 必须通过。"),
("md", "### 错误 1：对含文本缺失的列直接求平均"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
avg = df['english'].astype(float).mean()   # english 列里含有文本 '缺考'
assert avg > 0
print('错误1已修复')"""),
("md", "### 错误 2：dropna 忘了 subset，删掉了太多行"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
kept = df.dropna()                  # 只想保留 math 有成绩的行
assert len(kept) == 21
print('错误2已修复')"""),
("md", "### 错误 3：用 == 判断缺失值"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
n = (df['math'] == pd.NA).sum()     # 缺失值不能用 == 比较
assert int(n) == 3
print('错误3已修复')"""),
("md", "### 错误 4：fillna 的结果没有赋回去"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
df['math'].fillna(0)                # 返回值没有被使用
assert int(df['math'].isnull().sum()) == 0
print('错误4已修复')"""),
("md", "### 错误 5：有缺失的列直接 astype(int)"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
col = df['math'].astype(int)        # math 列有缺失值
assert len(col) == len(df)
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
english = pd.to_numeric(df['english'].replace('缺考', pd.NA), errors='coerce')
avg = english.mean()
assert avg > 0
print('错误1已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
kept = df.dropna(subset=['math'])
assert len(kept) >= 15
print('错误2已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
n = df['math'].isnull().sum()
assert int(n) == 3
print('错误3已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
df['math'] = df['math'].fillna(0)
assert int(df['math'].isnull().sum()) == 0
print('错误4已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
col = df['math'].dropna().astype(int)
assert len(col) == len(df) - 3
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 清洗电信客户数据（节选）\n" + NOTE +
 "\n\n`data/day03_telco.csv` 是客户数据的节选，包含空字符串和缺失值。按注释补全，所有 `assert` 必须通过。"),
("code", """import pandas as pd
import numpy as np
df = pd.read_csv('data/day03_telco.csv')
# <1> 统计每列缺失个数，结果为 miss
miss = ⟦df.isnull().sum()⟧
print(miss)"""),
("code", """# <2> 把 MonthlyCharges 列里的文本 '未知' 换成缺失值
df['MonthlyCharges'] = ⟦df['MonthlyCharges'].replace('未知', np.nan)⟧
# <3> 转成数字，转不了变成缺失（参数填空）
df['MonthlyCharges'] = pd.to_numeric(df['MonthlyCharges'], errors=⟦'coerce'⟧)
print('转换后缺失:', int(df['MonthlyCharges'].isnull().sum()))"""),
("code", """# <4> 只保留 tenure 和 MonthlyCharges 都有值的行，结果为 usable
usable = ⟦df.dropna(subset=['tenure', 'MonthlyCharges'])⟧
assert len(usable) == 30
# <5> 删除 customerID 这一列，结果为 slim
slim = ⟦usable.drop(columns=['customerID'])⟧
print(slim.columns.tolist())"""),
("code", """# <6> 按 gender+tenure 去重（重复注册的客户），结果结果为 dedup
dedup = ⟦slim.drop_duplicates(subset=['gender', 'tenure'])⟧
print('去重前:', len(slim), '去重后:', len(dedup))
print('月费平均:', round(dedup['MonthlyCharges'].mean(), 1))"""),
]

TEST = [
("md", "# 08 限时测试 · Day03（30 分钟）\n" + NOTE + "\n\n30 分钟内完成 6 处补全，所有 `assert` 通过为合格。"),
("code", """import pandas as pd
df = pd.read_csv('data/day03_scores.csv')
# 第1题：统计每列缺失个数，结果为 m
m = ⟦df.isnull().sum()⟧
# 第2题：把 english 列里的 '缺考' 换成缺失值
df['english'] = ⟦df['english'].replace('缺考', pd.NA)⟧
assert int(df['english'].isnull().sum()) == 2"""),
("code", """# 第3题：去掉“分”字后把 chinese 转成数字（转不了变缺失），结果结果为 num
num = ⟦pd.to_numeric(df['chinese'].str.replace('分', '', regex=False), errors='coerce')⟧
# 第4题：统计 chinese 无法转换（缺失）的个数，结果结果为 bad
bad = ⟦int(num.isnull().sum())⟧
print('无法转换:', bad)"""),
("code", """# 第5题：只删除 chinese 缺失的行，结果结果为 ok
ok = ⟦df.dropna(subset=['chinese'])⟧
assert len(ok) >= 15
# 第6题：用 chinese 的均值填补（不改变原列），结果结果为 fixed
fixed = ⟦num.fillna(num.mean())⟧
print(round(fixed.mean(), 1))
print('Day03 测试完成')"""),
]


def scores_csv():
    """Three kinds of dirty columns, on purpose:
       math / time : numeric columns with empty fields  -> pandas gives NaN
       english     : text column with '缺考'            -> stays text, mean() fails
       chinese     : text column with '85分' style     -> to_numeric(errors='coerce') needed"""
    header = "id,name,class,math,english,chinese,time"
    names = ["张伟", "王芳", "李娜", "刘洋", "陈静", "杨帆", "赵磊", "黄敏", "周涛", "吴倩",
             "徐强", "孙丽", "马超", "朱琳", "胡军", "郭鹏", "何悦", "高翔", "林菲", "罗成",
             "郑爽", "梁波", "谢婷", "韩雨"]
    math = [88, 92, 75, "", 66, 81, 95, 70, 84, "", 77, 89, 63, 91, 78, 85, 72, 96, 80, 69, "", 87, 74, 90]
    eng = ["70", "80", "65", "88", "缺考", "77", "92", "71", "83", "69", "75", "86", "缺考", "90", "78",
           "82", "66", "94", "79", "73", "68", "85", "61", "91"]
    chi = ["82分", "90分", "77分", "85分", "60分", "79分", "88分", "72分", "86分", "65分", "74分", "91分",
           "58分", "89分", "80分", "84分", "70分", "93分", "78分", "66分", "71分", "87分", "75分", "92分"]
    tim = [45, 52, 60, 38, "", 55, 48, 62, 50, 44, 58, "", 66, 47, 53, 51, 59, 41, 56, 61, 49, "", 54, 43]
    rows = []
    for i, n in enumerate(names):
        rows.append(f"S{i+1:03d},{n},{'一班' if i % 2 == 0 else '二班'},{math[i]},{eng[i]},{chi[i]},{tim[i]}")
    return "\n".join([header] + rows) + "\n"


def telco_csv():
    """Synthetic excerpt. MonthlyCharges uses the text '未知' and tenure uses '' so that the
    empty-string trap is real (pandas keeps those columns as text, not NaN)."""
    header = "customerID,gender,tenure,MonthlyCharges,Contract,Churn"
    rows = []
    for i in range(1, 33):
        gender = "Male" if i % 3 else "Female"
        tenure = str((i * 7) % 72)
        charge = f"{20 + (i * 3.7) % 70:.2f}"
        contract = ["Month-to-month", "One year", "Two year"][i % 3]
        churn = "Yes" if i % 4 == 0 else "No"
        if i in (5, 17):
            charge = "未知"                 # 文本形式的缺失
        if i in (9, 26):
            tenure = ""                    # 空字符串
        rows.append(f"C{i:03d},{gender},{tenure},{charge},{contract},{churn}")
    # two duplicate registrations: identical except customerID
    rows.append("C033," + rows[11].split(",", 1)[1])
    rows.append("C034," + rows[19].split(",", 1)[1])
    return "\n".join([header] + rows) + "\n"


DAY = {
    "id": "day03-data-cleaning", "module": "module1", "day": 3,
    "title": "数据质量分析与数据清洗", "difficulty": "入门", "minutes": 240,
    "dest": "模块一专项训练/Day03_数据清洗",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE},
    "bugfix": (BUGS, FIXED),
    "practice": [("md", PRACTICE[0][1])] + PRACTICE[1:],
    "test": TEST,
    "data": {"day03_scores.csv": scores_csv(), "day03_telco.csv": telco_csv()},
    "readme": "# Day03 · 数据质量分析与清洗\n\n"
              "**今天学什么**：缺失值与空字符串、to_numeric、dropna(subset)、fillna、drop、drop_duplicates、astype。\n\n"
              "**顺序（约 4 小时）**：01 讲解 → 03 函数名填空 → 04 参数填空 → 05 完整补全 → 06 错误修复 → 07 独立实训 → 08 限时测试。\n\n"
              "所有 `assert` 通过算完成。数据为合成教学数据。\n",
}

# 独立实训/限时测试也进入质量门：把它们当作练习对（含答案）
DAY["exercises"]["07_独立实训"] = DAY["practice"]
DAY["exercises"]["08_限时测试"] = DAY["test"]

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel)
    print("gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
