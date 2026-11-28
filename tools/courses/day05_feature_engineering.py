"""Day05 apply / lambda / map 与特征工程 (模块一专项训练, 校内功能复刻版)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day05 特征工程。数据为合成教学数据。"

LESSON = [
("md", "# Day05 · apply、lambda、map 与特征工程\n" + NOTE + "\n\n"
 "**学习目标**：会给 DataFrame 增加新列；用 `apply` + 函数、`apply` + `lambda`、`map` + 字典加工一列数据；"
 "理解“特征工程”就是把原始字段变成模型能用的字段。\n\n"
 "**竞赛提示**：官方样题要求用 `apply`/`lambda`/`map` 造出新特征，这一步通常占分很高。"),
("md", "## 1. 最简单的特征：一列 = 两列相乘\n最小示例：订单小表，金额 = 数量 × 单价。"),
("code", """import pandas as pd
orders = pd.DataFrame({'qty': [2, 1, 3], 'price': [10.0, 25.5, 4.0]})
orders['total'] = orders['qty'] * orders['price']
print(orders)"""),
("md", "## 2. apply + 自己写的函数\n`apply` 把函数作用到每一行（每一格）。先定义函数，再 `apply`。"),
("code", """def grade(score):
    if score >= 85:
        return 'A'
    elif score >= 60:
        return 'B'
    return 'C'

scores = pd.Series([92, 71, 55, 88])
print(scores.apply(grade))"""),
("md", "## 3. apply + lambda（一行搞定的小函数）\n`lambda 参数: 结果表达式`。适合很短的判断。"),
("code", """orders['level'] = orders['total'].apply(lambda x: '大额' if x >= 20 else '小额')
print(orders)"""),
("md", "## 4. map + 字典：把编码换成名字\n字典的键要和列里的值**类型一致**（数字 1 和字符串 '1' 不一样）。"
 "映射不到的值会变成 NaN。"),
("code", """codes = pd.Series([1, 2, 1, 3])
names = {1: '月付', 2: '一年', 3: '两年'}
print(codes.map(names))
bad = pd.Series(['1', '2'])
print(bad.map(names))       # 键是数字，列里是字符串 -> 全部 NaN"""),
("md", "## 5. 字符串加工：str 开头的方法\n`str.split`、`str.contains`、`str.replace`、`str.strip` 会返回新的 Series，可以再接 `.str[0]`。"),
("code", """addr = pd.Series(['南京-鼓楼', '苏州-工业园', '无锡-新吴'])
print(addr.str.split('-').str[0])
print(addr.str.contains('苏州'))"""),
("md", "## 6. 真实场景：把原始字段变成特征\n下面是电信客户的原始字段。我们造三个新特征：\n"
 "1. `charges_total = tenure * MonthlyCharges`（累计消费）\n"
 "2. `ContractCode = Contract.map(字典)`（文本转数字）\n"
 "3. `tenure_group = tenure.apply(lambda 分段)`（把连续数值分组）"),
("code", """tel = pd.DataFrame({'tenure': [1, 12, 36, 60], 'MonthlyCharges': [80.0, 55.5, 40.0, 25.0],
                   'Contract': ['Month-to-month', 'One year', 'Two year', 'Two year']})
tel['charges_total'] = tel['tenure'] * tel['MonthlyCharges']
tel['ContractCode'] = tel['Contract'].map({'Month-to-month': 0, 'One year': 1, 'Two year': 2})
tel['tenure_group'] = tel['tenure'].apply(lambda t: '新用户' if t <= 12 else '老用户')
print(tel)"""),
("md", "## 小结\n- 造新列：`df['新列'] = 表达式`。\n"
 "- 复杂判断：先写函数再 `apply`；一行判断用 `lambda`。\n"
 "- 编码换名字：`map(字典)`，注意键的类型。\n"
 "- 字符串：`str.split / str.contains / str.replace`。\n"
 "- 每造一个特征就打印一次，确认没有 NaN。"),
]

DEMO = [
("md", "【教学提示】先运行第 4 个单元格里的 bad.map(names)，让学生看到“类型不一致 → 全是 NaN”这个坑，再问他们怎么修。"),
("code", """# 【教师演示】完整的特征工程流水线，边讲边打印每一步
import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['total'] = df['qty'] * df['unit_price']
df['size'] = df['total'].apply(lambda x: '大额' if x >= 200 else '中额' if x >= 50 else '小额')
df['city'] = df['store'].str.split('-').str[0]
print(df.head(3))
print('各城市订单金额合计:')
print(df.groupby('city')['total'].sum())"""),
]

FILL_FN = [
("md", "# 03 函数名填空\n" + NOTE + "\n\n只缺 **函数名**。数据在 `data/day05_orders.csv`（列：order_id, store, qty, unit_price）。"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
# <1> 对 total 列逐格套用函数（函数名填空）
amount = df['qty'] * df['unit_price']
df['size'] = amount.⦇apply⦈(lambda x: '大额' if x >= 200 else '小额')
print(df['size'].value_counts())"""),
("code", """# <2> 把渠道编码换成中文名字（函数名填空）
df['channel_name'] = df['channel'].⦇map⦈({'M': '门店', 'W': '网店'})
# <3> 取 store 列中“-”前面的城市名（字符串方法名填空）
df['city'] = df['store'].⦇str⦈.split('-').str[0]
print(df[['store', 'city']].head(3))"""),
("code", """# <4> 判断 store 是否包含“网”字（字符串判断方法名填空）
df['is_online'] = df['store'].str.⦇contains⦈('网')
# <5> 去掉 store 列两端的空格（字符串方法名填空）
df['store'] = df['store'].str.⦇strip⦈()
print(df['is_online'].sum())"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n函数名已给出，只缺 **参数**。"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
# <1> 用 lambda 生成新列 size（填写 lambda 表达式）
df['size'] = (df['qty'] * df['unit_price']).apply(⦃lambda x: '大额' if x >= 200 else '小额'⦄)
print(df['size'].head(3))"""),
("code", """# <2> 填写 map 的字典参数
df['channel_name'] = df['channel'].map(⦃{'M': '门店', 'W': '网店'}⦄)
# <3> 填写 split 的分隔符参数
df['city'] = df['store'].str.split(⦃'-'⦄).str[0]
print(df['city'].head(3))"""),
("code", """df['amount'] = df['qty'] * df['unit_price']
# <4> 用 apply 把数量大于 5 的标记为 True（填写 lambda 条件表达式）
df['bulk'] = df['qty'].apply(⦃lambda q: q > 5⦄)
# <5> 统计各城市销售额（填写 groupby 与聚合参数）
by_city = df.groupby(⦃'city'⦄)['amount'].sum()
print(by_city)
# <6> 包含“网”字的记录数（填写 contains 参数）
n_online = int(df['store'].str.contains(⦃'网'⦄).sum())
print('网店订单:', n_online)"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n补出 **完整表达式**。"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
# <1> 计算每笔订单金额，结果为 df['total']
df['total'] = ⟦df['qty'] * df['unit_price']⟧
print(df['total'].head(3).tolist())"""),
("code", """# <2> 用 lambda 造出 '大额'/'小额' 两档，结果为 df['size']
df['size'] = ⟦df['total'].apply(lambda x: '大额' if x >= 200 else '小额')⟧
# <3> 统计 size 各档出现次数，结果为 counts
counts = ⟦df['size'].value_counts()⟧
print(counts)"""),
("code", """# <4> 把 channel 编码换成中文，结果为 df['channel_name']
df['channel_name'] = ⟦df['channel'].map({'M': '门店', 'W': '网店'})⟧
# <5> 造出“数量是否超过 5”的布尔特征，结果为 df['bulk']
df['bulk'] = ⟦df['qty'] > 5⟧
print(df[['qty', 'bulk']].head(3))"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n数据 `data/day05_orders.csv`。修改后 `assert` 必须通过。"),
("md", "### 错误 1：map 的字典键类型与列不一致"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['channel_name'] = df['channel'].map({1: '门店', 2: '网店'})
assert df['channel_name'].notnull().all()
print('错误1已修复')"""),
("md", "### 错误 2：def 写的函数忘了 return"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')

def tag(total):
    '大额' if total >= 200 else '小额'

df['size'] = df['qty'].mul(df['unit_price']).apply(tag)
assert set(df['size'].unique()) == {'大额', '小额'}
print('错误2已修复')"""),
("md", "### 错误 3：忘了 str 访问器，直接调用 split"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['city'] = df['store'].split('-').str[0]
assert df['city'].notnull().all()
print('错误3已修复')"""),
("md", "### 错误 4：处理结果没有赋回列"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['qty'] = df['qty'].replace(0, pd.NA)
df['qty'].fillna(0)                 # 返回值没有被赋回列
assert df['qty'].notna().all()
print('错误4已修复')"""),
("md", "### 错误 5：lambda 里用了 if 语句的写法（语法错误）"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['size'] = df['qty'].apply(lambda q:
    if q > 5:
        '批量'
    else:
        '普通')
assert df['size'].notnull().all()
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['channel_name'] = df['channel'].map({'M': '门店', 'W': '网店'})
assert df['channel_name'].notnull().all()
print('错误1已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')

def tag(total):
    return '大额' if total >= 200 else '小额'

df['size'] = df['qty'].mul(df['unit_price']).apply(tag)
assert set(df['size'].unique()) == {'大额', '小额'}
print('错误2已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['city'] = df['store'].str.split('-').str[0]
assert df['city'].notnull().all()
print('错误3已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['qty'] = df['qty'].replace(0, pd.NA)
df['qty'] = df['qty'].fillna(0)
assert df['qty'].notna().all()
print('错误4已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
df['size'] = df['qty'].apply(lambda q: '批量' if q > 5 else '普通')
assert df['size'].notnull().all()
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 电信客户特征工程\n" + NOTE +
 "\n\n`data/day05_customers.csv` 是客户数据（含 Contract 文本、tenure 月数、MonthlyCharges 月费）。"
 "按注释造出 6 个新特征，`assert` 必须通过。"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_customers.csv')
# <1> 累计消费 charges_total = tenure * MonthlyCharges
df['charges_total'] = ⟦df['tenure'] * df['MonthlyCharges']⟧
print(df['charges_total'].head(3).tolist())"""),
("code", """# <2> 用 map 把 Contract 换成数字编码 0/1/2，结果列 ContractCode
df['ContractCode'] = ⟦df['Contract'].map({'Month-to-month': 0, 'One year': 1, 'Two year': 2})⟧
assert df['ContractCode'].notnull().all()
# <3> 用 lambda 判断是否新用户（tenure <= 12），结果列 is_new
df['is_new'] = ⟦df['tenure'].apply(lambda t: t <= 12)⟧
print(df['is_new'].sum())"""),
("code", """# <4> 用 apply + 自定义函数给出服务等级 A/B/C（tenure>=36 为 A，>=12 为 B，其余 C）
def level(t):
    ⟦return 'A' if t >= 36 else ('B' if t >= 12 else 'C')⟧
df['level'] = df['tenure'].apply(level)
print(df['level'].value_counts().to_dict())"""),
("code", """# <5> 造出“月费是否偏高”特征（高于全体中位数为 True），结果列 high_fee
df['high_fee'] = ⟦df['MonthlyCharges'] > df['MonthlyCharges'].median()⟧
# <6> 造出 tenure 分段文本特征（用 apply + lambda：<=12 短期, <=36 中期, 其余长期），结果列 term_text
df['term_text'] = ⟦df['tenure'].apply(lambda t: '短期' if t <= 12 else ('中期' if t <= 36 else '长期'))⟧
assert df['term_text'].notna().all()
print(df[['tenure', 'term_text']].head(3))
print('特征列表:', [c for c in df.columns if c not in ('customerID', 'Churn')])"""),
]

TEST = [
("md", "# 08 限时测试 · Day05（30 分钟）\n" + NOTE + "\n\n补全 6 处，`assert` 全部通过为合格。"),
("code", """import pandas as pd
df = pd.read_csv('data/day05_orders.csv')
# 第1题：数量乘以单价得到金额，结果结果 total
total = ⟦df['qty'] * df['unit_price']⟧
# 第2题：把金额套上“大额/小额”标签，结果结果 size
size = ⟦total.apply(lambda x: '大额' if x >= 200 else '小额')⟧
assert size.notna().all()"""),
("code", """# 第3题：把 channel 编码换成中文名字，结果结果 name
name = ⟦df['channel'].map({'M': '门店', 'W': '网店'})⟧
assert name.notna().all()
# 第4题：取出 store 里的城市名（“-”前面部分），结果结果 city
city = ⟦df['store'].str.split('-').str[0]⟧
print(city.head(3).tolist())"""),
("code", """# 第5题：判断 store 是否含“网”字，结果结果 online
online = ⟦df['store'].str.contains('网')⟧
# 第6题：统计网店订单数（用上一步的 online）
n = ⟦int(online.sum())⟧
assert n >= 1
print('Day05 测试完成')"""),
]


def orders_csv():
    header = "order_id,store,qty,unit_price,channel"
    rows = []
    for i in range(1, 25):
        city = ["南京", "苏州", "无锡", "北京"][(i - 1) % 4]
        store = f"{city}-{'网点%02d' % ((i % 6) + 1)}" if i % 3 else f"{city}-网店{ i % 4 + 1}"
        qty = i % 9
        price = round(9.9 + (i * 7.3) % 90, 1)
        channel = "M" if i % 2 else "W"
        rows.append(f"O{i:03d},{store},{qty},{price},{channel}")
    return "\n".join([header] + rows) + "\n"


def customers_csv():
    header = "customerID,tenure,MonthlyCharges,Contract,Churn"
    rows = []
    for i in range(1, 31):
        tenure = (i * 11) % 70
        charge = round(20 + (i * 5.1) % 65, 2)
        contract = ["Month-to-month", "One year", "Two year"][i % 3]
        churn = "Yes" if tenure < 12 else "No"
        rows.append(f"C{i:03d},{tenure},{charge},{contract},{churn}")
    return "\n".join([header] + rows) + "\n"


DAY = {
    "id": "day05-feature-engineering", "module": "module1", "day": 5,
    "title": "apply、lambda、map 与特征工程", "difficulty": "进阶", "minutes": 240,
    "dest": "模块一专项训练/Day05_特征工程",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE,
                  "07_独立实训": PRACTICE, "08_限时测试": TEST},
    "bugfix": (BUGS, FIXED),
    "practice": PRACTICE, "test": TEST,
    "data": {"day05_orders.csv": orders_csv(), "day05_customers.csv": customers_csv()},
    "readme": "# Day05 · apply、lambda、map 与特征工程\n\n"
              "**今天学什么**：造新列、apply + 函数、apply + lambda、map 字典映射、字符串 str 方法。\n\n"
              "**顺序（约 4 小时）**：01 讲解 → 03 函数名填空 → 04 参数填空 → 05 完整补全 → 06 错误修复 → 07 独立实训（电信客户特征工程）→ 08 限时测试。\n\n"
              "数据为合成教学数据。\n",
}

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel, "gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
