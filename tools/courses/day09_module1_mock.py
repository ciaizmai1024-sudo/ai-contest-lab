"""Day09 模块一综合模拟：官方 13 步骤完整流程（校内功能复刻版）。

步骤编号严格对应官方学生组模块一（电信客户流失数据分析）的 13 个步骤组，
数据换成本校合成数据，避免学生背答案。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = ("> 校内功能复刻版 · Day09 模块一综合模拟。步骤编号对应官方模块一的 13 个步骤组，"
        "数据为本校合成教学数据（300 行）。")
PRE = ("import numpy as np\nimport pandas as pd\nimport matplotlib\nmatplotlib.use('Agg')\n"
       "import matplotlib.pyplot as plt\nimport seaborn as sns\n"
       "sns.set_theme()\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False\n"
       "from sklearn.model_selection import train_test_split\n"
       "from sklearn.preprocessing import StandardScaler\n"
       "from sklearn.ensemble import RandomForestClassifier\n"
       "FILE = 'data/day09_customers.csv'")

SERVICE_COLS = ("'PhoneService', 'MultipleLines', 'InternetService', 'OnlineSecurity', "
                "'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies'")

LESSON = [
("md", "# Day09 · 模块一综合模拟（13 个步骤完整走一遍）\n" + NOTE + "\n\n"
 "**竞赛提示**：官方模块一就是按下面 13 个步骤组做的（读取 → 质量 → 清洗 → 异常值 → 特征 → 可视化 → "
 "编码 → 建模 → 特征重要性）。考试时按这个顺序写，即使某一步不会，也要把前后的代码写完整。\n\n"
 "1 读取与概览｜2 数据质量｜3 清洗｜4 异常值(IQR)｜5 特征派生(5.1/5.2/5.3)｜"
 "6 可视化(6.1~6.7)｜7 标签编码｜8 One-Hot｜9 特征与标准化｜10 相关性热力图｜11 标准化前后对比｜"
 "12 数据划分｜13 随机森林与特征重要性"),
("code", PRE + "\ndf = pd.read_csv(FILE)\nprint(df.shape)"),

("md", "## 步骤 1 读取与概览：shape / head / info"),
("code", """print('形状:', df.shape)
print(df.head())
df.info()"""),
("md", "## 步骤 2 数据质量：每列缺失数、只看有缺失的列、文本缺失个数\n"
 "本数据的 `TotalCharges` 里有文本 `NA` 和空串，所以这一列是文本型，必须先处理。"),
("code", """missing = df.isnull().sum()
print(missing[missing > 0])
print('文本 NA 的个数:', (df['TotalCharges'] == 'NA').sum())
print('空串的个数:', (df['TotalCharges'] == '').sum())"""),
("md", "## 步骤 3 清洗：文本缺失换 NaN → 转数值 → 删缺失行 → 删无用列"),
("code", """df['TotalCharges'] = df['TotalCharges'].replace({'NA': np.nan, '': np.nan})
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
df = df.dropna()
df = df.drop('customerID', axis=1)
print('清洗后形状:', df.shape)"""),
("md", "## 步骤 4 异常值：Q1 / Q3 / IQR / 上下限，保留正常范围\n接着 Day04 的 IQR 方法，对三个数值列依次过滤。"),
("code", """num_cols = ['tenure', 'MonthlyCharges', 'TotalCharges']
for col in num_cols:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    df = df[(df[col] >= lower) & (df[col] <= upper)]
print('过滤后行数:', len(df))"""),
("md", "## 步骤 5 特征派生\n5.1 平均月消费 `AvgCharges`；5.2 用 `apply(lambda 行: ..., axis=1)` 统计服务数量 "
 "`ServiceCount`；5.3 用 `apply` 把合同变成长期合同标记 `IsLongTerm`。"),
("code", """df['AvgCharges'] = df['TotalCharges'] / (df['tenure'] + 1)
service_cols = [""" + SERVICE_COLS + """]
df['ServiceCount'] = df[service_cols].apply(lambda r: (r != 'No').sum(), axis=1)
df['IsLongTerm'] = df['Contract'].apply(lambda x: 0 if x == 'Month-to-month' else 1)
print(df[['AvgCharges', 'ServiceCount', 'IsLongTerm']].head())"""),
("md", "## 步骤 6 可视化（6.1 柱状图 6.2 直方图 6.3 计数图 6.4 箱线图 6.5 交叉表堆叠图 6.6 密度图 6.7 箱线图）"),
("code", """churn_counts = df['Churn'].value_counts()
plt.figure(figsize=(6, 3))
plt.bar(churn_counts.index.tolist(), churn_counts.values)
plt.xlabel('是否流失')
plt.ylabel('客户数')
plt.title('6.1 客户流失分布')
plt.show()"""),
("code", """df[['tenure', 'MonthlyCharges', 'TotalCharges']].hist(figsize=(10, 4))
plt.tight_layout()
plt.show()"""),
("code", """sns.countplot(x='InternetService', hue='Churn', data=df)
plt.title('6.3 宽带类型与流失')
plt.show()
sns.boxplot(x='Churn', y='MonthlyCharges', data=df)
plt.title('6.4 流失与月消费的箱线图')
plt.show()"""),
("code", """churn_rate = pd.crosstab(df['Contract'], df['Churn'], normalize='index')
churn_rate.plot(kind='bar', stacked=True, figsize=(6, 4))
plt.title('6.5 合同类型与流失率')
plt.show()
sns.kdeplot(x='tenure', hue='Churn', data=df, fill=True)
plt.title('6.6 在网时长与流失')
plt.show()
sns.boxplot(x='Churn', y='ServiceCount', data=df)
plt.title('6.7 服务数量与流失')
plt.show()"""),
("md", "## 步骤 7 标签编码：把 Churn 变成 0/1（用 map）"),
("code", """df['ChurnFlag'] = df['Churn'].map({'No': 0, 'Yes': 1})
print(df['ChurnFlag'].value_counts().to_dict())"""),
("md", "## 步骤 8 One-Hot 编码：把文本列变成 0/1 列"),
("code", """enc = pd.get_dummies(df, dtype=int)
print('编码后列数:', enc.shape[1])"""),
("md", "## 步骤 9 特征 X、标签 y、标准化（只在训练集上 fit）\n"
 "注意：这里为了和官方步骤一致先标准化，步骤 12 再划分；**考试更推荐的顺序是先划分再标准化**（Day08 讲过）。"),
("code", """y = enc['Churn_Yes']
X = enc.drop(columns=['Churn_Yes', 'Churn_No'])
scaler = StandardScaler()
X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=X.columns)
print(X_scaled.head())"""),
("md", "## 步骤 10 相关性热力图（coolwarm，中心 0）"),
("code", """corr = X_scaled.corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr, cmap='coolwarm', center=0)
plt.title('步骤10 特征相关性')
plt.show()"""),
("md", "## 步骤 11 标准化前后对比（看标准化有没有改变形状）"),
("code", """plt.figure(figsize=(8, 3))
plt.subplot(1, 2, 1)
plt.hist(X['tenure'], bins=30)
plt.title('标准化前 tenure')
plt.subplot(1, 2, 2)
plt.hist(X_scaled['tenure'], bins=30)
plt.title('标准化后 tenure')
plt.show()"""),
("md", "## 步骤 12 划分训练集/测试集（test_size=0.2, random_state=42, stratify=y）"),
("code", """X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y)
print('训练集:', len(X_train), '测试集:', len(X_test))"""),
("md", "## 步骤 13 随机森林 + 特征重要性（取前 10 名并画条形图）"),
("code", """model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
print('测试集准确率:', round(model.score(X_test, y_test), 3))
imp = model.feature_importances_
top = np.argsort(imp)[-10:]
plt.figure(figsize=(7, 4))
plt.barh([X.columns[i] for i in top], imp[top])
plt.title('步骤13 最重要的 10 个特征')
plt.show()
print('最重要特征:', X.columns[top[-1]])"""),
("md", "## 小结：写代码的顺序就是得分顺序\n"
 "读到数据先看形状与信息 → 查缺失 → 清洗 → 过滤异常值 → 造特征 → 画图回答业务问题 → 编码 → 建模 → 看特征重要性。\n"
 "**每一步都留下 print 或图**，评分时能证明你真的做了。"),
]

DEMO = [
("md", "【教学提示】同一份数据，先按官方顺序做一遍（已在上一个单元格），再演示两处常见失分点："
 "①标准化在划分之前做（数据泄漏）②crosstab 忘记 normalize='index'，把“人数”当成“流失率”来讲。"
 "现场提问：步骤 6.5 的图应该怎么读？"),
("code", """# 【教师演示】正确做法 vs 常见错误
df2 = pd.read_csv(FILE)
df2['TotalCharges'] = pd.to_numeric(df2['TotalCharges'].replace({'NA': np.nan, '': np.nan}),
                                    errors='coerce')
df2 = df2.dropna()
counts = pd.crosstab(df2['Contract'], df2['Churn'])
print('未归一化（人数）:')
print(counts)
print('归一化后（每行流失率）:')
print(pd.crosstab(df2['Contract'], df2['Churn'], normalize='index').round(3))
# 常见失分点：先标准化再划分
X_all = pd.get_dummies(df2.drop(columns=['customerID', 'Churn']), dtype=int)
y_all = (df2['Churn'] == 'Yes').astype(int)
bad_scaled = StandardScaler().fit_transform(X_all)
Xtr, Xte, ytr, yte = train_test_split(bad_scaled, y_all, test_size=0.2, random_state=42, stratify=y_all)
m = RandomForestClassifier(n_estimators=60, random_state=42).fit(Xtr, ytr)
print('泄漏流程准确率(偏乐观):', round(m.score(Xte, yte), 3))"""),
]

FILL_FN = [
("md", "# 03 函数名填空（模块一 13 步骤）\n" + NOTE +
 "\n\n只缺 **函数名/属性名**。按步骤顺序做，运行后有图有输出即为正确。数据 `data/day09_customers.csv`。"),
("code", PRE + """
df = pd.read_csv(FILE)
# 步骤1 <1> 输出数据集形状
print('形状:', df.⦇shape⦈)"""),
("code", """# 步骤1 <2> 输出每列类型与非空数量
df.⦇info⦈()
# 步骤2 <3> 统计每列缺失值数量
missing = df.⦇isnull⦈().sum()
print(missing[missing > 0])"""),
("code", """# 步骤3 <4> 删除含缺失值的行
df = df.⦇dropna⦈()
# 步骤3 <5> 删除 customerID 列
df = df.⦇drop⦈('customerID', axis=1)
# 步骤4 <6> 取第一四分位数
Q1 = df['tenure'].⦇quantile⦈(0.25)
print('Q1 =', Q1)"""),
("code", """# 步骤7 <7> 把 Churn 映射成 0/1
df['ChurnFlag'] = df['Churn'].⦇map⦈({'No': 0, 'Yes': 1})
print(df['ChurnFlag'].value_counts().to_dict())
# 步骤8 <8> 对整表做 One-Hot 编码
enc = pd.⦇get_dummies⦈(df, dtype=int)
print('编码后列数:', enc.shape[1])
# 步骤13 <9> 训练随机森林（方法名）
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.⦇fit⦈(enc.drop(columns=['ChurnFlag', 'Churn_Yes', 'Churn_No']), df['ChurnFlag'])
print('训练完成')"""),
]

FILL_ARG = [
("md", "# 04 参数填空（模块一 13 步骤）\n" + NOTE + "\n\n函数名已给出，只缺 **参数或取值**。数据 `data/day09_customers.csv`。"),
("code", PRE + """
df = pd.read_csv(FILE)
# 步骤3 <1> 文本列转数值，转换失败的值变成 NaN（填写 errors 参数）
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors=⦃'coerce'⦄)
print(df['TotalCharges'].isnull().sum(), '个无法转换的值')"""),
("code", """# 步骤3 <2> 按列删除 customerID（填写 axis 参数）
df = df.drop('customerID', axis=⦃1⦄)
assert 'customerID' not in df.columns
# 步骤4 <3> 第三四分位数（填写分位数参数）
Q3 = df['MonthlyCharges'].quantile(⦃0.75⦄)
print('Q3 =', round(Q3, 2))"""),
("code", """Q1 = df['MonthlyCharges'].quantile(0.25)
IQR = Q3 - Q1
# 步骤4 <4> 异常值上界（填写完整表达式）
upper = Q3 + ⦃1.5 * IQR⦄
print('上界 =', round(upper, 2))
# 步骤5.2 <5> 按行统计服务数量（填写 axis 参数）
service_cols = [""" + SERVICE_COLS + """]
df['ServiceCount'] = df[service_cols].apply(lambda r: (r != 'No').sum(), axis=⦃1⦄)
print(df['ServiceCount'].head())"""),
("code", """# 步骤6.5 <6> 按行归一化（填写 normalize 参数）
churn_rate = pd.crosstab(df['Contract'], df['Churn'], normalize=⦃'index'⦄)
print(churn_rate.round(3))
# 步骤10 <7> 相关性热力图用蓝红配色、以 0 为中心（填写两个参数）
enc = pd.get_dummies(df, dtype=int)
corr = enc.corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr, cmap=⦃'coolwarm'⦄,
            center=⦃0⦄)
plt.show()"""),
("code", """y = (df['Churn'] == 'Yes').astype(int)
X = enc.drop(columns=['Churn_Yes', 'Churn_No'])
# 步骤12 <8> 测试集占 20%（填写参数取值）
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=⦃0.2⦄, random_state=42)
# 步骤12 <9> 按标签分层抽样（填写参数取值）
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42,
                                                   stratify=⦃y⦄)
print('测试集行数:', len(X_test))"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全（模块一 13 步骤）\n" + NOTE + "\n\n补出 **完整语句**。数据 `data/day09_customers.csv`。"),
("code", PRE + """
df = pd.read_csv(FILE)
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')
df = df.dropna().drop('customerID', axis=1)
# 步骤5.1 <1> 新增平均月消费列 AvgCharges（用 TotalCharges 除以 tenure+1）
⟦df['AvgCharges'] = df['TotalCharges'] / (df['tenure'] + 1)⟧
print(df['AvgCharges'].head())"""),
("code", """# 步骤5.3 <2> 新增长期合同标记 IsLongTerm（Month-to-month 记 0，其它记 1）
⟦df['IsLongTerm'] = df['Contract'].apply(lambda x: 0 if x == 'Month-to-month' else 1)⟧
print(df['IsLongTerm'].value_counts().to_dict())
# 步骤6.4 <3> 画流失与月费的箱线图
⟦sns.boxplot(x='Churn', y='MonthlyCharges', data=df)⟧
plt.title('6.4 流失与月消费')
plt.show()"""),
("code", """# 步骤6.5 <4> 生成按行归一化的合同/流失交叉表，结果 churn_rate
churn_rate = ⟦pd.crosstab(df['Contract'], df['Churn'], normalize='index')⟧
print(churn_rate.round(3))
# 步骤7 <5> 把 Churn 映射为 0/1，结果 ChurnFlag
df['ChurnFlag'] = ⟦df['Churn'].map({'No': 0, 'Yes': 1})⟧
print(df['ChurnFlag'].mean().round(3))"""),
("code", """# 步骤9 <6> 取出标签 y 与特征表 X（去掉编码后的 Churn 两列）
enc = pd.get_dummies(df, dtype=int)
y = ⟦enc['ChurnFlag']⟧
X = ⟦enc.drop(columns=['ChurnFlag'])⟧
print('特征列数:', X.shape[1])"""),
("code", """# 步骤12 <7> 划分数据（20% 测试集、随机种子 42、按 y 分层）
X_train, X_test, y_train, y_test = ⟦train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)⟧
print(len(X_train), len(X_test))
# 步骤13 <8> 训练随机森林（100 棵树、随机种子 42）并打分
model = RandomForestClassifier(n_estimators=100, random_state=42)
⟦model.fit(X_train, y_train)⟧
print('准确率:', round(model.score(X_test, y_test), 3))"""),
]

BUGS = [
("md", "# 06 错误修复（模块一常见失分点）\n" + NOTE + "\n\n每格一个错误，修改后必须能运行且 `assert` 通过。"
 "数据 `data/day09_customers.csv`。"),
("md", "### 错误 1：dropna 的结果没有赋回变量（后面用的还是旧表）"),
("code", """import numpy as np
import pandas as pd
df = pd.read_csv('data/day09_customers.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')
df.dropna()
assert df['TotalCharges'].isnull().sum() == 0
print('错误1已修复')"""),
("md", "### 错误 2：drop 删列时没有写 axis，默认删的是行标签"),
("code", """import pandas as pd
df = pd.read_csv('data/day09_customers.csv')
df = df.drop('customerID')
assert 'customerID' not in df.columns
print('错误2已修复')"""),
("md", "### 错误 3：IQR 下界写成加号，正常客户被删光了"),
("code", """import numpy as np
import pandas as pd
df = pd.read_csv('data/day09_customers.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')
df = df.dropna()
q1 = df['tenure'].quantile(0.25)
q3 = df['tenure'].quantile(0.75)
iqr = q3 - q1
lower = q1 + 1.5 * iqr
df = df[df['tenure'] >= lower]
assert len(df) > 150
print('错误3已修复')"""),
("md", "### 错误 4：stratify 传成了特征表 X"),
("code", """import pandas as pd
from sklearn.model_selection import train_test_split
df = pd.read_csv('data/day09_customers.csv')
y = (df['Churn'] == 'Yes').astype(int)
X = pd.get_dummies(df.drop(columns=['customerID', 'Churn']), dtype=int)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=X)
assert len(X_test) > 0
print('错误4已修复')"""),
("md", "### 错误 5：直接拿含文本列的原始表画热力图（要先编码、只留数值）"),
("code", """import matplotlib
matplotlib.use('Agg')
import numpy as np
import pandas as pd
import seaborn as sns
df = pd.read_csv('data/day09_customers.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')
df = df.dropna().drop('customerID', axis=1)
sns.heatmap(df, cmap='coolwarm', center=0)
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import numpy as np
import pandas as pd
df = pd.read_csv('data/day09_customers.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')
df = df.dropna()
assert df['TotalCharges'].isnull().sum() == 0
print('错误1已修复')"""),
("md", ""),
("code", """import pandas as pd
df = pd.read_csv('data/day09_customers.csv')
df = df.drop('customerID', axis=1)
assert 'customerID' not in df.columns
print('错误2已修复')"""),
("md", ""),
("code", """import numpy as np
import pandas as pd
df = pd.read_csv('data/day09_customers.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')
df = df.dropna()
q1 = df['tenure'].quantile(0.25)
q3 = df['tenure'].quantile(0.75)
iqr = q3 - q1
lower = q1 - 1.5 * iqr
df = df[df['tenure'] >= lower]
assert len(df) > 150
print('错误3已修复')"""),
("md", ""),
("code", """import pandas as pd
from sklearn.model_selection import train_test_split
df = pd.read_csv('data/day09_customers.csv')
y = (df['Churn'] == 'Yes').astype(int)
X = pd.get_dummies(df.drop(columns=['customerID', 'Churn']), dtype=int)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
assert len(X_test) > 0
print('错误4已修复')"""),
("md", ""),
("code", """import matplotlib
matplotlib.use('Agg')
import numpy as np
import pandas as pd
import seaborn as sns
df = pd.read_csv('data/day09_customers.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')
df = df.dropna().drop('customerID', axis=1)
enc = pd.get_dummies(df, dtype=int)
sns.heatmap(enc.corr(), cmap='coolwarm', center=0)
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 模块一完整流程（自己写）\n" + NOTE +
 "\n\n按步骤把 13 个步骤组做完，**每个空都要写成完整语句**，所有 `assert` 通过为合格。"
 "数据 `data/day09_customers.csv`。"),
("code", PRE + """
df = pd.read_csv(FILE)
# 步骤2 <1> 统计每列缺失数量，只打印有缺失的列
missing = df.isnull().sum()
print(⟦missing[missing > 0]⟧)
# 步骤3 <2> 把 TotalCharges 的文本缺失换成 NaN
df['TotalCharges'] = ⟦df['TotalCharges'].replace({'NA': np.nan, '': np.nan})⟧
print(df['TotalCharges'].isnull().sum())"""),
("code", """# 步骤3 <3> 转成数值列（转换失败记为 NaN）
df['TotalCharges'] = ⟦pd.to_numeric(df['TotalCharges'], errors='coerce')⟧
# 步骤3 <4> 删除有缺失的行，并删除 customerID 列
df = ⟦df.dropna().drop('customerID', axis=1)⟧
assert df.shape[1] < 25
# 步骤4 <5> 用 IQR 只保留 tenure 在正常范围内的客户
Q1, Q3 = df['tenure'].quantile(0.25), df['tenure'].quantile(0.75)
IQR = Q3 - Q1
df = ⟦df[(df['tenure'] >= Q1 - 1.5 * IQR) & (df['tenure'] <= Q3 + 1.5 * IQR)]⟧
assert len(df) > 150
print('过滤后行数:', len(df))"""),
("code", """# 步骤5.1 <6> 新增 AvgCharges（TotalCharges / (tenure+1)）
⟦df['AvgCharges'] = df['TotalCharges'] / (df['tenure'] + 1)⟧
# 步骤5.2 <7> 新增 ServiceCount（统计每行不是 'No' 的服务列数量）
service_cols = [""" + SERVICE_COLS + """]
df['ServiceCount'] = ⟦df[service_cols].apply(lambda r: (r != 'No').sum(), axis=1)⟧
print(df[['AvgCharges', 'ServiceCount']].describe().round(2))"""),
("code", """# 步骤6.3 <8> 画宽带类型与流失的计数图（用颜色区分是否流失）
⟦sns.countplot(x='InternetService', hue='Churn', data=df)⟧
plt.title('6.3 宽带类型与流失')
plt.show()
# 步骤6.5 <9> 生成按行归一化的合同/流失交叉表，结果 churn_rate
churn_rate = ⟦pd.crosstab(df['Contract'], df['Churn'], normalize='index')⟧
print(churn_rate.round(3))"""),
("code", """# 步骤8 <10> 对整表做 One-Hot 编码，结果 enc
enc = ⟦pd.get_dummies(df, dtype=int)⟧
# 步骤9 <11> 取出标签 y 与特征 X（去掉编码后的流失列）
y = ⟦enc['Churn_Yes']⟧
X = ⟦enc.drop(columns=['Churn_Yes', 'Churn_No'])⟧
assert X.shape[1] == enc.shape[1] - 2
print('特征列数:', X.shape[1])"""),
("code", """# 步骤12 <12> 划分训练/测试集（20%、随机种子 42、按标签分层）
X_train, X_test, y_train, y_test = ⟦train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)⟧
# 步骤13 <13> 训练随机森林，准确率必须高于 0.7 才算合格
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
acc = ⟦model.score(X_test, y_test)⟧
print('准确率:', round(acc, 3))
assert acc > 0.7
print('步骤13 最重要特征:', X.columns[np.argmax(model.feature_importances_)])
print('Day09 独立实训完成')"""),
]

TEST = [
("md", "# 08 限时测试 · 模块一完整流程（建议 60 分钟内完成）\n" + NOTE +
 "\n\n**没有任何提示文字**，只给每个空的编号和要求。所有 `assert` 通过为满分。数据 `data/day09_customers.csv`。"),
("code", PRE + """
df = pd.read_csv(FILE)
# <1>
⟦print(df.shape)⟧
# <2>
⟦missing = df.isnull().sum()⟧
print(missing[missing > 0])"""),
("code", """# <3>
df['TotalCharges'] = ⟦pd.to_numeric(df['TotalCharges'].replace({'NA': np.nan, '': np.nan}), errors='coerce')⟧
# <4>
df = ⟦df.dropna().drop('customerID', axis=1)⟧
assert df.shape[0] < 300"""),
("code", """# <5>
Q1 = ⟦df['MonthlyCharges'].quantile(0.25)⟧
# <6>
Q3 = ⟦df['MonthlyCharges'].quantile(0.75)⟧
# <7>
upper = ⟦Q3 + 1.5 * (Q3 - Q1)⟧
df = df[df['MonthlyCharges'] <= upper]
assert len(df) > 150"""),
("code", """# <8>
⟦df['AvgCharges'] = df['TotalCharges'] / (df['tenure'] + 1)⟧
# <9>
df['IsLongTerm'] = ⟦df['Contract'].apply(lambda x: 0 if x == 'Month-to-month' else 1)⟧
assert set(df['IsLongTerm'].unique()) == {0, 1}"""),
("code", """# <10>
⟦sns.countplot(x='InternetService', hue='Churn', data=df)⟧
# <11>
churn_rate = ⟦pd.crosstab(df['Contract'], df['Churn'], normalize='index')⟧
assert (churn_rate.sum(axis=1).round(6) == 1).all()
plt.show()"""),
("code", """# <12>
enc = ⟦pd.get_dummies(df, dtype=int)⟧
# <13>
y = ⟦enc['Churn_Yes']⟧
X = ⟦enc.drop(columns=['Churn_Yes', 'Churn_No'])⟧"""),
("code", """# <14>
X_train, X_test, y_train, y_test = ⟦train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)⟧
# <15>
model = RandomForestClassifier(n_estimators=100, random_state=42)
⟦model.fit(X_train, y_train)⟧
# <16>
acc = ⟦model.score(X_test, y_test)⟧
print('准确率:', round(acc, 3))
assert acc > 0.7
print('Day09 限时测试完成')"""),
]


def customers_csv():
    header = ("customerID,gender,SeniorCitizen,Partner,Dependents,tenure,PhoneService,MultipleLines,"
              "InternetService,OnlineSecurity,OnlineBackup,DeviceProtection,TechSupport,StreamingTV,"
              "StreamingMovies,Contract,PaperlessBilling,PaymentMethod,MonthlyCharges,TotalCharges,Churn")
    rows = []
    internet = ["DSL", "Fiber optic", "No"]
    contracts = ["Month-to-month", "One year", "Two year"]
    pay = ["Electronic check", "Mailed check", "Bank transfer (automatic)"]
    for i in range(300):
        tenure = 1 + (i * 7) % 72
        contract = contracts[i % 3]
        charge = round(19.5 + (i * 3.7) % 76, 2)
        total = round(tenure * charge + 20, 2)
        tc = str(total)
        if i % 23 == 0:
            tc = "NA"
        elif i % 31 == 0:
            tc = ""
        yes_no = lambda k: "Yes" if (i + k) % 3 else "No"          # noqa: E731
        net = internet[i % 3]
        rows.append(",".join([
            f"C{i:04d}", "Male" if i % 2 else "Female", str(i % 5 == 0 and 1 or 0),
            yes_no(1), yes_no(2), str(tenure), "Yes", yes_no(3), net,
            yes_no(4) if net != "No" else "No", yes_no(5) if net != "No" else "No",
            yes_no(6) if net != "No" else "No", yes_no(7) if net != "No" else "No",
            yes_no(8) if net != "No" else "No", yes_no(9) if net != "No" else "No",
            contract, yes_no(10), pay[i % 3], str(charge), tc,
            "Yes" if (tenure <= 12 and contract == "Month-to-month") or i % 9 == 0 else "No",
        ]))
    return "\n".join([header] + rows) + "\n"


DAY = {
    "id": "day09-module1-mock", "module": "module1", "day": 9,
    "title": "模块一综合模拟：13 个步骤完整流程（清洗→特征→可视化→建模）",
    "difficulty": "综合", "minutes": 300, "dest": "模块一专项训练/Day09_模块一综合模拟",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE,
                  "07_独立实训": PRACTICE, "08_限时测试": TEST},
    "bugfix": (BUGS, FIXED),
    "practice": PRACTICE, "test": TEST,
    "data": {"day09_customers.csv": customers_csv()},
    "readme": "# Day09 · 模块一综合模拟（13 个步骤）\n\n"
              "**步骤编号与官方模块一一致**：1 读取 → 2 质量 → 3 清洗 → 4 异常值 → 5 特征派生 → "
              "6 可视化（6.1~6.7）→ 7 标签编码 → 8 One-Hot → 9 特征与标准化 → 10 相关性热力图 → "
              "11 标准化前后对比 → 12 数据划分 → 13 随机森林与特征重要性。\n\n"
              "**难度分档（同一流程 4 个版本）**：03 函数名 → 04 参数 → 05 完整补全 → 07 独立实训（自己写）"
              "→ 08 限时测试（无提示）。\n\n"
              "**与官方样题的区别**：数据换成本校合成的 300 行电信数据，避免背答案；"
              "填空位置与官方不完全一致，但每一步要写的代码类型一致。\n\n"
              "**合格标准**：07、08 里的 assert 全部通过，且准确率 > 0.7。\n",
}

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel, "gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
