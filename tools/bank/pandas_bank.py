"""题库 · Pandas 80 题 (对应 Day02 / Day03 / Day04 / Day05)."""
from common import PRE, q

SC = ("df = pd.DataFrame({'name': ['张三', '李四', '王五', '赵六'],\n"
      "                  'cls': ['一班', '一班', '二班', '二班'],\n"
      "                  'math': [88, 55, 72, 91],\n"
      "                  'english': [70, 66, 81, 59]})")
SA = ("df = pd.DataFrame({'city': ['南京', '苏州', '南京', '无锡', '苏州'],\n"
      "                   'amount': [120, 80, 200, 60, 90],\n"
      "                   'month': ['1月', '1月', '2月', '2月', '3月']})")
TC = ("df = pd.DataFrame({'Contract': ['月付', '年付', '月付', '两年', '年付', '月付'],\n"
      "                   'tenure': [3, 24, 8, 40, 15, 60],\n"
      "                   'Churn': ['是', '否', '是', '否', '否', '是']})")

Q = [
# --- 1 读取与概览 (10)
q("pd-01", 2, "Pandas/读取", "blank", PRE + """
from io import StringIO
df = pd.____(StringIO('name,score\\n张三,80'))     # 读 CSV (竞赛里读文件路径)
print(type(df).__name__, df.shape)""", "read_csv", expected="DataFrame (1, 2)",
  accepted=["read_csv"], why="竞赛第一步几乎都是 read_csv"),
q("pd-02", 2, "Pandas/概览", "output", PRE + SC + """
print(df.shape)""", "(4, 4)", why="shape = (行数, 列数)"),
q("pd-03", 2, "Pandas/概览", "blank", PRE + SC + """
print(df.____(3).to_dict('records')[0]['name'])   # 看前 3 行""", "head",
  expected="张三", accepted=["head"], why="head(n) 取前 n 行"),
q("pd-04", 2, "Pandas/概览", "output", PRE + SC + """
print(sorted(df.columns.tolist()))""", "['cls', 'english', 'math', 'name']", why="columns 是列名"),
q("pd-05", 2, "Pandas/概览", "output", PRE + SC + """
print(int(len(df)))""", "4", why="len(df) 是行数"),
q("pd-06", 2, "Pandas/列取值", "output", PRE + SC + """
print(df['math'].tolist())""", "[88, 55, 72, 91]", why="df['列名'] 取一列"),
q("pd-07", 2, "Pandas/列取值", "blank", PRE + SC + """
print(df.math.____().round(2))     # 求 math 列平均值""", "mean", expected="76.5", accepted=["mean"], why="Series.mean()"),
q("pd-08", 2, "Pandas/列取值", "output", PRE + SC + """
print(df[['name', 'math']].values.tolist()[0])""", "['张三', 88]", why="两个方括号取多列"),
q("pd-09", 2, "Pandas/行选取", "output", PRE + SC + """
print(df.loc[0, 'math'])""", "88", why="loc 按标签取标量"),
q("pd-10", 2, "Pandas/行选取", "output", PRE + SC + """
print(df.iloc[1]['name'])""", "李四", why="iloc 按位置取行"),
# --- 2 筛选与布尔索引 (8)
q("pd-11", 4, "Pandas/筛选", "output", PRE + SC + """
print(df[df['math'] >= 60]['name'].tolist())""", "['张三', '王五', '赵六']", why="布尔索引筛选行"),
q("pd-12", 4, "Pandas/筛选", "blank", PRE + SC + """
print(df[df['math'] ____].shape[0])   # 只保留不及格(小于60)的行
# 期望 1""", "< 60", expected="1", accepted=["< 60", "<60", "<= 59"], why="条件写在方括号里"),
q("pd-13", 4, "Pandas/筛选", "output", PRE + SC + """
print(df[(df['math'] >= 60) & (df['english'] >= 60)]['name'].tolist())""", "['张三', '王五']",
  why="两个条件要用 & 且各自加括号"),
q("pd-14", 4, "Pandas/筛选", "output", PRE + SA + """
print(df[df['city'] == '南京']['amount'].sum())""", "320", why="先筛选再聚合"),
q("pd-15", 4, "Pandas/筛选", "blank", PRE + SA + """
print(df[df['city'].____(['南京', '苏州'])]['amount'].sum())   # 城市在这两个里
# 期望 490""", "isin", expected="490", accepted=["isin"], why="isin 判断是否在集合里"),
q("pd-16", 4, "Pandas/筛选", "output", PRE + SC + """
print(df.query('math < 60')['name'].tolist())""", "['李四']", why="query 写法也可得分"),
q("pd-17", 4, "Pandas/布尔统计", "output", PRE + SC + """
print(int((df['math'] > 80).sum()))""", "2", why="True 计数"),
q("pd-18", 4, "Pandas/布尔赋值", "blank", PRE + SC + """
df.loc[df['math'] < 60, 'flag'] = '补考'
print(int(df['flag'].____().sum()))   # 统计被标记的人数""", "notna", expected="1", accepted=["notna", "count"],
  why="按条件打标签是清洗常用手法"),
# --- 3 缺失值 (10)
q("pd-19", 3, "Pandas/缺失值", "output", PRE + """
df = pd.DataFrame({'a': [1, None, 3], 'b': [None, 2, None]})
print(df.isnull().sum().tolist())""", "[1, 2]", why="每列缺失数"),
q("pd-20", 3, "Pandas/缺失值", "blank", PRE + """
df = pd.DataFrame({'a': [1, None, 3]})
print(df.____().sum().sum())      # 只统计缺失值""", "isnull", expected="1", accepted=["isnull", "isna"],
  why="isnull/isna 作用相同"),
q("pd-21", 3, "Pandas/缺失值", "output", PRE + """
df = pd.DataFrame({'a': [1, None, 3]})
print(df.dropna().values.tolist())""", "[[1.0], [3.0]]", why="dropna 删掉含缺失的行"),
q("pd-22", 3, "Pandas/缺失值", "blank", PRE + """
df = pd.DataFrame({'a': [1, None, 3]})
print(df['a'].____(0).tolist())    # 缺失值填 0""", "fillna", expected="[1.0, 0.0, 3.0]", accepted=["fillna"],
  why="fillna 补值, 比赛里常考"),
q("pd-23", 3, "Pandas/缺失值", "output", PRE + """
df = pd.DataFrame({'a': ['x', None, 'x']})
print(int(df['a'].notna().sum()))""", "2", why="notna 取反"),
q("pd-24", 3, "Pandas/文本缺失", "blank", PRE + """
df = pd.DataFrame({'分数': ['85', '缺考', '90']})
df['分数'] = df['分数'].____('缺考', np.nan)
print(df['分数'].isnull().sum())""", "replace", expected="1", accepted=["replace"],
  why="文本缺失要先换成 NaN 才能转数值"),
q("pd-25", 3, "Pandas/文本缺失", "blank", PRE + """
df = pd.DataFrame({'分数': ['85', 'N/A', '90']})
s = pd.to_numeric(df['分数'], errors=____)
print(s.isnull().tolist())""", "'coerce'", expected="[False, True, False]", accepted=["'coerce'", '"coerce"'],
  why="errors='coerce' 把转不了的值变成 NaN"),
q("pd-26", 3, "Pandas/类型转换", "output", PRE + """
df = pd.DataFrame({'分': ['85分', '90分']})
s = pd.to_numeric(df['分'].str.replace('分', '', regex=False))
print(int(s.sum()))""", "175", why="先用 .str 去掉单位, 再 to_numeric"),
q("pd-27", 3, "Pandas/类型转换", "output", PRE + """
df = pd.DataFrame({'a': ['1', '2']})
print(pd.to_numeric(df['a']).sum())""", "3", why="字符串列不会自动相加为数字"),
q("pd-28", 3, "Pandas/删除列", "blank", PRE + """
df = pd.DataFrame({'a': [1], 'b': [2]})
df = df.drop('a', axis=____)
print(df.columns.tolist())""", "1", expected="['b']", accepted=["1"], why="删列 axis=1, 删行 axis=0"),
# --- 4 排序 (5)
q("pd-29", 2, "Pandas/排序", "output", PRE + SC + """
print(df.sort_values('math')['name'].tolist())""", "['李四', '王五', '张三', '赵六']", why="默认升序"),
q("pd-30", 2, "Pandas/排序", "blank", PRE + SC + """
print(df.sort_values('math', ascending=____)['name'].tolist()[0])  # 从大到小""", "False",
  expected="赵六", accepted=["False"], why="ascending=False 降序"),
q("pd-31", 2, "Pandas/排序", "output", PRE + SA + """
print(df.sort_values(['city', 'amount'])['amount'].tolist())""", "[120, 200, 60, 80, 90]", why="多列排序先按第一列"),
q("pd-32", 2, "Pandas/极值", "output", PRE + SC + """
print(df.nlargest(2, 'math')['name'].tolist())""", "['赵六', '张三']", why="nlargest 取前 N 名"),
q("pd-33", 2, "Pandas/极值", "blank", PRE + SC + """
print(df['math'].____())            # 最高分
# 期望 91""", "max", expected="91", accepted=["max"], why="Series.max()"),
# --- 5 分组聚合 (12)
q("pd-34", 2, "Pandas/分组", "output", PRE + SC + """
print(df.groupby('cls')['math'].mean().round(1).tolist())""", "[71.5, 81.5]", why="按班分组求平均"),
q("pd-35", 2, "Pandas/分组", "blank", PRE + SC + """
print(df.groupby('cls')['math'].____().tolist())   # 每班人数""", "count", expected="[2, 2]", accepted=["count", "size"],
  why="count 统计非空个数"),
q("pd-36", 2, "Pandas/分组", "output", PRE + SA + """
print(df.groupby('city')['amount'].sum().to_dict())""", "{'南京': 320, '无锡': 60, '苏州': 170}", why="分组求和"),
q("pd-37", 2, "Pandas/分组", "output", PRE + SA + """
print(df.groupby('month')['amount'].sum().tolist())""", "[200, 260, 90]", why="按月汇总"),
q("pd-38", 4, "Pandas/分组", "output", PRE + TC + """
print(df.groupby('Contract')['tenure'].mean().round(1).to_dict())""",
  "{'两年': 40.0, '年付': 19.5, '月付': 23.7}", why="分组均值, 用于业务对比"),
q("pd-39", 2, "Pandas/聚合", "blank", PRE + SC + """
print(df[['math', 'english']].____().round(1).tolist())  # 两列的总和""", "sum", expected="[306, 276]",
  accepted=["sum"], why="对数值列整体聚合"),
q("pd-40", 2, "Pandas/聚合", "output", PRE + SC + """
print(df[['math']].agg(['mean', 'max']).round(1).values.tolist())""", "[[76.5], [91.0]]", why="agg 一次算多个统计量"),
q("pd-41", 2, "Pandas/描述统计", "output", PRE + SC + """
print(round(float(df['math'].std()), 2))""", "16.58", why="样本标准差 ddof=1"),
q("pd-42", 2, "Pandas/描述统计", "output", PRE + SC + """
print(float(df['math'].median()))""", "80.0", why="中位数"),
q("pd-43", 4, "Pandas/分位数", "output", PRE + """
s = pd.Series([10, 20, 30, 40, 50, 60])
print(float(s.quantile(0.25)))""", "22.5", why="quantile 是 IQR 的基础"),
q("pd-44", 4, "Pandas/IQR", "blank", PRE + """
s = pd.Series([10, 20, 30, 40, 50, 200])
q1, q3 = s.quantile(0.25), s.quantile(0.75)
iqr = q3 - q1
keep = s[(s >= q1 - 1.5 * iqr) & (s ____ q3 + 1.5 * iqr)]
print(keep.tolist())""", "<=", expected="[10, 20, 30, 40, 50]", accepted=["<=", "<"], why="IQR 上界过滤异常值"),
q("pd-45", 4, "Pandas/IQR", "output", PRE + """
s = pd.Series([1, 2, 3, 4, 100])
q1, q3 = s.quantile(0.25), s.quantile(0.75)
print(round(float(q3 - q1), 2))""", "2.0", why="IQR = Q3 - Q1"),
# --- 6 交叉表 / 透视 (6)
q("pd-46", 7, "Pandas/交叉表", "output", PRE + TC + """
print(pd.crosstab(df['Contract'], df['Churn']).to_dict())""",
  "{'否': {'两年': 1, '年付': 2, '月付': 0}, '是': {'两年': 0, '年付': 0, '月付': 3}}", why="两个分类的组合计数"),
q("pd-47", 7, "Pandas/交叉表", "blank", PRE + TC + """
t = pd.____(df['Contract'], df['Churn'])
print(t.sum().sum())""", "crosstab", expected="6", accepted=["crosstab"], why="交叉表函数名"),
q("pd-48", 7, "Pandas/交叉表", "output", PRE + TC + """
t = pd.crosstab(df['Contract'], df['Churn'], normalize='index')
print(t['是'].round(3).to_dict())""", "{'两年': 0.0, '年付': 0.0, '月付': 1.0}", why="按行归一化=流失率"),
q("pd-49", 7, "Pandas/交叉表", "blank", PRE + TC + """
t = pd.crosstab(df['Contract'], df['Churn'], normalize=____)
print(round(float(t.sum(axis=1).max()), 2))
# 期望 1.0 (每行加起来等于 1)""", "'index'", expected="1.0", accepted=["'index'", '"index"'],
  why="normalize='index' 按行归一化"),
q("pd-50", 7, "Pandas/透视表", "output", PRE + SA + """
print(pd.pivot_table(df, index='city', columns='month', values='amount', aggfunc='sum').fillna(0).values.tolist())""",
  "[[120.0, 200.0, 0.0], [0.0, 60.0, 0.0], [80.0, 0.0, 90.0]]", why="透视表=分组交叉"),
q("pd-51", 7, "Pandas/透视表", "blank", PRE + SA + """
print(pd.pivot_table(df, index='city', values='amount', aggfunc=____).to_dict()['amount'])
# 期望 {'南京': 320, '无锡': 60, '苏州': 170}""", "'sum'", expected="{'南京': 320, '无锡': 60, '苏州': 170}",
  accepted=["'sum'", '"sum"', "sum"], why="aggfunc 决定聚合方式"),
# --- 7 新增列 / apply / map (6)
q("pd-52", 5, "Pandas/新列", "blank", PRE + SA + """
df['double'] = df['amount'] ____ 2
print(df['double'].tolist()[0])""", "*", expected="240", accepted=["*"], why="整列可以直接做算术"),
q("pd-53", 5, "Pandas/新列", "output", PRE + SA + """
df['rate'] = (df['amount'] / 100).round(2)
print(df['rate'].tolist()[:3])""", "[1.2, 0.8, 2.0]", why="新增列=新公式"),
q("pd-54", 5, "Pandas/apply", "blank", PRE + SC + """
df['pass'] = df['math'].apply(lambda x: '及格' if ____ else '不及格')
print(df['pass'].tolist())
# 期望 ['及格', '不及格', '及格', '及格']""", "x >= 60", expected="['及格', '不及格', '及格', '及格']",
  accepted=["x >= 60", "x>=60", "x > 59"], why="apply + lambda + 三元表达式"),
q("pd-55", 5, "Pandas/map", "blank", PRE + TC + """
df['ChurnFlag'] = df['Churn'].____({'是': 1, '否': 0})
print(int(df['ChurnFlag'].sum()))""", "map", expected="3", accepted=["map", "replace"],
  why="map 做分类到数字的编码, 是建模前必做"),
q("pd-56", 5, "Pandas/apply 行", "blank", PRE + """
df = pd.DataFrame({'a': [1, 2], 'b': [3, 4]})
df['s'] = df[['a', 'b']].apply(lambda r: r['a'] + r['b'], axis=____)
print(df['s'].tolist())""", "1", expected="[4, 6]", accepted=["1"], why="按行 apply 要写 axis=1"),
q("pd-57", 5, "Pandas/字符串方法", "output", PRE + """
df = pd.DataFrame({'电话': ['138-0000-0000', '139 1111 2222']})
print(df['电话'].str.replace('-', '').str.replace(' ', '').tolist()[0])""", "13800000000",
  why="列的字符串方法用 .str"),
# --- 8 去重 / 合并 / 其它 (5)
q("pd-58", 3, "Pandas/去重", "output", PRE + """
df = pd.DataFrame({'id': [1, 1, 2]})
print(len(df.drop_duplicates()))""", "2", why="drop_duplicates 按整行去重"),
q("pd-59", 3, "Pandas/去重", "blank", PRE + """
df = pd.DataFrame({'id': [1, 1, 2], 'v': [5, 5, 9]})
print(len(df.drop_duplicates(subset=['____'])))   # 按 id 去重
# 期望 2""", "id", expected="2", accepted=["id", "id', 'v"], why="subset 指定按哪些列判断重复"),
q("pd-60", 3, "Pandas/计数", "output", PRE + TC + """
print(df['Contract'].value_counts().to_dict())""", "{'月付': 3, '年付': 2, '两年': 1}", why="value_counts 统计类别"),
q("pd-61", 3, "Pandas/重置索引", "output", PRE + SA + """
print(df[df['amount'] > 100].reset_index(drop=True)['city'].tolist()[0])""", "南京", why="筛选后索引不连续"),
q("pd-62", 3, "Pandas/列改名", "blank", PRE + """
df = pd.DataFrame({'总分': [100]})
df = df.rename(columns={'总分': '____'})
print(df.columns.tolist())""", "total", expected="['total']", accepted=["total"],
  why="rename 改列名, 中英文混排时要统一")
,
# --- 9 读取与容错 (4)
q("pd-63", 3, "Pandas/读取容错", "output", PRE + """
from io import StringIO
txt = 'a,b\\n1,2\\n3,4'
df = pd.read_csv(StringIO(txt))
print(list(df.columns))""", "['a', 'b']", why="read_csv 自动把首行当表头"),
q("pd-64", 3, "Pandas/读取容错", "blank", PRE + """
from io import StringIO
df = pd.read_csv(StringIO('a,b\\n1,x'), dtype=____)
print(df['b'].dtype, df['a'].dtype)""", "str", expected="str str",
  accepted=["str", "'str'"], why="dtype=str 先全部按文本读, 再手工清洗"),
q("pd-65", 3, "Pandas/读取列选取", "blank", PRE + """
from io import StringIO
df = pd.read_csv(StringIO('a,b,c\\n1,2,3'), usecols=____)
print(df.columns.tolist())""", "['a', 'c']", expected="['a', 'c']", accepted=["['a', 'c']", "[\"a\", \"c\"]"],
  why="usecols 只读需要的列"),
q("pd-66", 3, "Pandas/缺失读取", "output", PRE + """
from io import StringIO
df = pd.read_csv(StringIO('a\\n1\\nN/A\\n3'))
print(int(df['a'].isnull().sum()))""", "1", why="'N/A' 默认被当缺失"),
# --- 10 综合应用 (14)
q("pd-67", 9, "Pandas/综合", "output", PRE + TC + """
print(round(float(df[df['Churn'] == '是']['tenure'].mean()), 1))""", "23.7", why="流失客户平均在网时长"),
q("pd-68", 9, "Pandas/综合", "blank", PRE + TC + """
rate = (df['Churn'] == '是').____()
print(round(float(rate), 2))""", "mean", expected="0.5", accepted=["mean"],
  why="比率 = 平均布尔值"),
q("pd-69", 9, "Pandas/综合", "output", PRE + TC + """
df['长期'] = (df['tenure'] > 12).astype(int)
print(df['长期'].tolist())""", "[0, 1, 0, 1, 1, 1]", why="比较结果转 0/1"),
q("pd-70", 9, "Pandas/综合", "blank", PRE + SA + """
top = df.groupby('city')['amount'].sum().____(1)
print(top.index[0])""", "nlargest", expected="南京", accepted=["nlargest"],
  why="找贡献最大的类别"),
q("pd-71", 9, "Pandas/综合", "output", PRE + SA + """
print(int((df['amount'] > 100).sum()))""", "2", why="条件计数"),
q("pd-72", 9, "Pandas/综合", "output", PRE + SC + """
df['avg'] = (df['math'] + df['english']) / 2
print(df['avg'].round(1).tolist()[0])""", "79.0", why="两列运算"),
q("pd-73", 9, "Pandas/综合", "output", PRE + SC + """
df['等级'] = df['math'].apply(lambda x: '优' if x >= 85 else ('良' if x >= 70 else '差'))
print(df.sort_values('math')['等级'].tolist())""", "['差', '良', '优', '优']",
  why="嵌套条件表达式是分层常用写法", level="进阶"),
q("pd-74", 9, "Pandas/综合", "output", PRE + """
df = pd.DataFrame({'月': [1, 1, 2], '额': [10, 20, 40]})
print(df.groupby('月')['额'].sum().pct_change().fillna(0).round(2).tolist())""", "[0.0, 0.33]",
  why="增长率=pct_change", level="进阶"),
q("pd-75", 9, "Pandas/综合", "output", PRE + """
df = pd.DataFrame({'a': [1, 2, 3, 4]})
print(round(float(df['a'].rolling(2).mean().dropna().iloc[0]), 2))""", "1.5", why="滚动均值, 趋势分析", level="进阶"),
q("pd-76", 9, "Pandas/综合", "blank", PRE + """
df = pd.DataFrame({'城市': ['A', 'B'], '销售额': [10, 20]})
df['占比'] = df['销售额'] / df['销售额'].____()
print(df['占比'].tolist())""", "sum", expected="[0.3333333333333333, 0.6666666666666666]", accepted=["sum"],
  why="除以总计得到占比"),
q("pd-77", 9, "Pandas/综合", "output", PRE + """
df = pd.DataFrame({'x': [1, 2], 'y': [3, 4]})
print(df.T.values.tolist())""", "[[1, 2], [3, 4]]", why="T 是转置"),
q("pd-78", 9, "Pandas/综合", "blank", PRE + """
df = pd.DataFrame({'x': [1, 2, 3]})
print(df['x'].____().tolist())      # 逐行累加
# 期望 [1, 3, 6]""", "cumsum", expected="[1, 3, 6]", accepted=["cumsum"],
  why="cumsum 累计求和", level="进阶"),
q("pd-79", 9, "Pandas/综合", "output", PRE + """
df = pd.DataFrame({'a': [5, 15], 'b': [1, 2]})
print(df.clip(upper=10)['a'].tolist())""", "[5, 10]", why="clip 把超上限的值压回上限", level="进阶"),
q("pd-80", 9, "Pandas/综合", "output", PRE + """
df = pd.DataFrame({'开始': ['2026-01-01', '2026-01-03']})
df['开始'] = pd.to_datetime(df['开始'])
print(int(df['开始'].max().day))""", "3", why="时间列先 to_datetime 再比较", level="进阶"),
]
