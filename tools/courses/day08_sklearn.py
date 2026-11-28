"""Day08 Scikit-learn 建模流程 (模块一专项训练, 校内功能复刻版)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day08 Scikit-learn。数据为合成教学数据。"
PRE = ("import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"
       "import pandas as pd\nimport seaborn as sns\nimport numpy as np\n"
       "sns.set_theme()\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False")

LESSON = [
("md", "# Day08 · Scikit-learn：编码、标准化、划分、随机森林\n" + NOTE + "\n\n"
 "**学习目标**：把表格变成“特征 X + 标签 y”；会用 One-Hot 编码、StandardScaler 标准化、"
 "train_test_split 划分、RandomForestClassifier 训练与预测；会看特征重要性和相关性热力图。\n\n"
 "**竞赛提示**：官方样题要求训练随机森林模型并报告准确率与特征重要性。"
 "**标准化必须在划分之后、只在训练集上 fit**，否则会把测试集的信息泄漏进训练（叫数据泄漏）。"),
("code", PRE + "\nimport sklearn\nprint('sklearn', sklearn.__version__)"),
("md", "## 1. 特征 X 与标签 y\n标签是我们要预测的那一列；特征是其它能用来预测的列。"
 "先把文本列编码成数字（One-Hot：把每个类别变成一列 0/1）。"),
("code", """d = pd.DataFrame({'city': ['南京', '苏州', '南京', '无锡'],
                  'tenure': [3, 12, 24, 6],
                  'churn': [1, 0, 0, 1]})
enc = pd.get_dummies(d['city'], prefix='city', dtype=int)
X = pd.concat([enc, d[['tenure']]], axis=1)
y = d['churn']
print(X)
print('标签:', y.tolist())"""),
("md", "## 2. 划分训练集与测试集\n`train_test_split(X, y, test_size=0.25, random_state=42)`。"
 "训练集用来学，测试集用来评估（模型没见过的数据）。`random_state` 让结果可重复。"),
("code", """from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5, random_state=42)
print('训练集行数:', len(X_train), '测试集行数:', len(X_test))"""),
("md", "## 3. 标准化：先 fit 训练集，再 transform 两边\n`StandardScaler` 把数值列变成均值 0、方差 1。"
 "**只在训练集上 fit**，然后用同一个 scaler 去 transform 测试集。"),
("code", """from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
Xs_train = scaler.fit_transform(X_train)
Xs_test = scaler.transform(X_test)     # 注意：这里用 transform，不是 fit_transform
print('训练集标准化后均值:', np.round(Xs_train.mean(axis=0), 3))
print('测试集标准化后均值:', np.round(Xs_test.mean(axis=0), 3))"""),
("md", "## 4. 随机森林：fit 训练，predict 测试，score 打分\n`RandomForestClassifier(n_estimators=100, random_state=42)`。"
 "`n_estimators` 是树的数量，`random_state` 保证可重复。"),
("code", """from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(Xs_train, y_train)
acc = model.score(Xs_test, y_test)
print('测试集准确率:', round(acc, 3))"""),
("md", "## 5. 特征重要性\n随机森林给出 `feature_importances_`（加起来等于 1）。"
 "把特征名和重要性配对，再用柱状图展示，就知道哪个特征最有用。"),
("code", """imp = pd.Series(model.feature_importances_, index=X.columns)
print(imp.sort_values(ascending=False).round(3))
plt.figure(figsize=(5, 2))
plt.barh(imp.index.tolist(), imp.values)
plt.title('特征重要性')
plt.show()"""),
("md", "## 6. 相关性热力图\n`X.corr()` 得到相关系数矩阵（-1 到 1）；"
 "用 `sns.heatmap(corr, annot=True, cmap='coolwarm')` 看哪些特征高度相关（|r| 接近 1）。"),
("code", """corr = X.corr()
print(corr.round(2))
sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f')
plt.title('特征相关性热力图')
plt.show()"""),
("md", "## 标准流程（考试按这个顺序写）\n"
 "```\n1 读数据 → 2 清洗（Day03）→ 3 造特征（Day05）\n"
 "4 One-Hot 编码 → 5 train_test_split → 6 StandardScaler(只在训练集 fit)\n"
 "7 RandomForest fit → 8 predict / score → 9 特征重要性 + 相关性热力图\n```\n"),
]

DEMO = [
("md", "【教学提示】演示时故意先把数据标准化再划分，再问“这样有什么问题？”（答案：测试集信息泄漏）。"
 "然后跑正确顺序，对比两次结果。"),
("code", """# 【教师演示】完整流程 + 泄漏对比
tel = pd.read_csv('data/day08_customers.csv')
tel['ChurnFlag'] = (tel['Churn'] == 'Yes').astype(int)
enc = pd.get_dummies(tel[['Contract']], prefix='Contract', dtype=int)
X = pd.concat([tel[['tenure', 'MonthlyCharges']], enc], axis=1)
y = tel['ChurnFlag']
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
sc = StandardScaler().fit(Xtr)
Xtr_s, Xte_s = sc.transform(Xtr), sc.transform(Xte)
m = RandomForestClassifier(n_estimators=100, random_state=42).fit(Xtr_s, ytr)
print('正确流程 测试集准确率:', round(m.score(Xte_s, yte), 3))
bad = StandardScaler().fit_transform(X)      # 泄漏：在全部数据上 fit
Xb_tr, Xb_te, _, _ = train_test_split(bad, y, test_size=0.3, random_state=42, stratify=y)
mb = RandomForestClassifier(n_estimators=100, random_state=42).fit(Xb_tr, ytr)
print('泄漏流程   测试集准确率:', round(mb.score(Xb_te, yte), 3), '(看起来更高, 其实不可信)')"""),
]

EXTRA_TEACHER = {
    "08_补充_网格搜索入门": [
        ("md", "# 补充：调参入门（教师拓展材料，选学）\n" + NOTE +
         "\n\n比赛现场不一定要调参，但如果时间富余，用 `GridSearchCV` 找一组更好的参数。"),
        ("code", """from sklearn.model_selection import GridSearchCV
grid = GridSearchCV(RandomForestClassifier(random_state=42),
                    {'n_estimators': [50, 200], 'max_depth': [3, 8, None]}, cv=3)
tel = pd.read_csv('data/day08_customers.csv')
tel['ChurnFlag'] = (tel['Churn'] == 'Yes').astype(int)
X = pd.concat([tel[['tenure', 'MonthlyCharges']],
               pd.get_dummies(tel[['Contract']], prefix='Contract', dtype=int)], axis=1)
grid.fit(X, tel['ChurnFlag'])
print('最佳参数:', grid.best_params_)
print('最佳交叉验证得分:', round(grid.best_score_, 3))"""),
    ],
}

FILL_FN = [
("md", "# 03 函数名填空\n" + NOTE + "\n\n只缺 **函数名/属性名**。数据 `data/day08_customers.csv`"
 "（列：tenure, MonthlyCharges, Contract, Churn）。先运行下面的准备单元格。"),
("code", PRE + """
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
tel['ChurnFlag'] = (tel['Churn'] == 'Yes').astype(int)
# <1> 对 Contract 做 One-Hot 编码（函数名填空）
enc = pd.⦇get_dummies⦈(tel[['Contract']], prefix='Contract', dtype=int)
X = pd.concat([tel[['tenure', 'MonthlyCharges']], enc], axis=1)
y = tel['ChurnFlag']"""),
("code", """# <2> 划分训练集与测试集（函数名填空）
X_train, X_test, y_train, y_test = train_⦇test_split⦈(X, y, test_size=0.3, random_state=42)
print(len(X_train), len(X_test))
# <3> 在训练集上拟合并返回结果（方法名填空）
scaler = StandardScaler()
Xs_train = scaler.⦇fit_transform⦈(X_train)"""),
("code", """# <4> 用训练好的 scaler 处理测试集（方法名填空：不能再次 fit）
Xs_test = scaler.⦇transform⦈(X_test)
# <5> 训练随机森林（方法名填空）
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.⦇fit⦈(Xs_train, y_train)
# <6> 在测试集上打分（方法名填空）
score = model.⦇score⦈(Xs_test, y_test)
print('准确率:', round(score, 3))
# <7> 读取特征重要性（属性名填空，注意结尾没有括号）
imp = model.⦇feature_importances_⦈
print(imp.round(3))"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n函数名已给出，只缺 **参数或取值**。数据 `data/day08_customers.csv`。"),
("code", PRE + """
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
tel['ChurnFlag'] = (tel['Churn'] == 'Yes').astype(int)
enc = pd.get_dummies(tel[['Contract']], prefix=⦃'Contract'⦄, dtype=int)
X = pd.concat([tel[['tenure', 'MonthlyCharges']], enc], axis=1)
y = tel['ChurnFlag']"""),
("code", """# <2> 测试集占 30%，随机种子 7（填写两个参数）
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=⦃0.3⦄,
                                                   random_state=⦃7⦄)
print(len(X_train), len(X_test))"""),
("code", """sc = StandardScaler()
Xtr_s = sc.fit_transform(X_train)
Xte_s = sc.transform(X_test)
# <3> 用 120 棵树、随机种子 7 建随机森林（填写两个参数）
model = RandomForestClassifier(n_estimators=⦃120⦄,
                               random_state=⦃7⦄)
model.fit(Xtr_s, y_train)
print('准确率:', round(model.score(Xte_s, y_test), 3))"""),
("code", """# <4> 画特征重要性横向柱状图（填写 barh 参数）
imp = pd.Series(model.feature_importances_, index=X.columns)
plt.figure(figsize=(5, 2))
plt.barh(⦃imp.index.tolist(), imp.values⦄)
plt.title('特征重要性')
plt.show()
# <5> 相关性热力图显示两位小数（填写 fmt 参数）
sns.heatmap(X.corr(), annot=True, fmt=⦃'.2f'⦄, cmap='coolwarm')
plt.show()"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n补出 **完整语句**。数据 `data/day08_customers.csv`。"),
("code", PRE + """
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
# <1> 把 Churn 的 Yes/No 变成 1/0，结果结果 y
y = ⟦(tel['Churn'] == 'Yes').astype(int)⟧
print(y.value_counts().to_dict())"""),
("code", """# <2> 造出特征表 X：tenure、MonthlyCharges 加上 Contract 的 One-Hot 编码
enc = ⟦pd.get_dummies(tel[['Contract']], prefix='Contract', dtype=int)⟧
X = pd.concat([tel[['tenure', 'MonthlyCharges']], enc], axis=1)
print(X.columns.tolist())
# <3> 划分训练/测试集（30% 测试集，随机种子 42）
X_train, X_test, y_train, y_test = ⟦train_test_split(X, y, test_size=0.3, random_state=42)⟧
print(len(X_train), len(X_test))"""),
("code", """# <4> 只在训练集上拟合标准化器，并返回两份标准化结果
scaler = StandardScaler()
Xs_train = ⟦scaler.fit_transform(X_train)⟧
Xs_test = ⟦scaler.transform(X_test)⟧
# <5> 训练随机森林并输出测试集准确率
model = RandomForestClassifier(n_estimators=80, random_state=42)
⟦model.fit(Xs_train, y_train)⟧
print('准确率:', round(model.score(Xs_test, y_test), 3))"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n数据 `data/day08_customers.csv`。修改后 `assert` 必须通过。"),
("md", "### 错误 1：还没 fit 就 transform"),
("code", """import pandas as pd
from sklearn.preprocessing import StandardScaler
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
Xs = StandardScaler().transform(X)
assert Xs.shape[0] == len(tel)
print('错误1已修复')"""),
("md", "### 错误 2：test_size 取值超出范围"),
("code", """import pandas as pd
from sklearn.model_selection import train_test_split
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
label = (tel['Churn'] == 'Yes').astype(int)
X_train, X_test, y_train, y_test = train_test_split(X, label, test_size=1.4, random_state=42)
assert len(X_test) > 0
print('错误2已修复')"""),
("md", "### 错误 3：特征表里包含了标签列"),
("code", """import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
label = (tel['Churn'] == 'Yes').astype(int)
X = tel.copy()
A_train, A_test, a_train, a_test = train_test_split(X, label, test_size=0.3, random_state=42)
model = RandomForestClassifier(n_estimators=30, random_state=42)
assert 'Churn' not in A_train.columns
print('错误3已修复')"""),
("md", "### 错误 4：n_estimators 写成了字符串"),
("code", """import pandas as pd
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
label = (tel['Churn'] == 'Yes').astype(int)
model = RandomForestClassifier(n_estimators='50', random_state=42)
model.fit(X, label)
assert model.score(X, label) > 0.5
print('错误4已修复')"""),
("md", "### 错误 5：没有 random_state，两次划分结果不一致（不可复现）"),
("code", """import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
label = (tel['Churn'] == 'Yes').astype(int)
a1, _, _, _ = train_test_split(X, label, test_size=0.3)
a2, _, _, _ = train_test_split(X, label, test_size=0.3)
assert np.array_equal(a1.index.to_numpy(), a2.index.to_numpy())
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import pandas as pd
from sklearn.preprocessing import StandardScaler
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
Xs = StandardScaler().fit_transform(X)
assert Xs.shape[0] == len(tel)
print('错误1已修复')"""),
("md", ""),
("code", """import pandas as pd
from sklearn.model_selection import train_test_split
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
label = (tel['Churn'] == 'Yes').astype(int)
X_train, X_test, y_train, y_test = train_test_split(X, label, test_size=0.3, random_state=42)
assert len(X_test) > 0
print('错误2已修复')"""),
("md", ""),
("code", """import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
label = (tel['Churn'] == 'Yes').astype(int)
X = tel[['tenure', 'MonthlyCharges', 'Contract']]
X_train, X_test, y_train, y_test = train_test_split(X, label, test_size=0.3, random_state=42)
model = RandomForestClassifier(n_estimators=30, random_state=42)
assert 'Churn' not in X_train.columns
print('错误3已修复')"""),
("md", ""),
("code", """import pandas as pd
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
label = (tel['Churn'] == 'Yes').astype(int)
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X, label)
assert model.score(X, label) > 0.5
print('错误4已修复')"""),
("md", ""),
("code", """import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
tel = pd.read_csv('data/day08_customers.csv')
X = tel[['tenure', 'MonthlyCharges']]
label = (tel['Churn'] == 'Yes').astype(int)
a1, _, _, _ = train_test_split(X, label, test_size=0.3, random_state=42)
a2, _, _, _ = train_test_split(X, label, test_size=0.3, random_state=42)
assert np.array_equal(a1.index.to_numpy(), a2.index.to_numpy())
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 训练流失预测模型\n" + NOTE +
 "\n\n`data/day08_customers.csv`。按标准流程做完整建模，`assert` 必须通过。"),
("code", PRE + """
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
# <1> 标签 y：Churn 为 Yes 记 1，否则 0
y = ⟦(tel['Churn'] == 'Yes').astype(int)⟧
assert set(y.unique()) <= {0, 1}"""),
("code", """# <2> 特征 X：tenure、MonthlyCharges 加 Contract 的 One-Hot 编码
enc = ⟦pd.get_dummies(tel[['Contract']], prefix='Contract', dtype=int)⟧
X = pd.concat([tel[['tenure', 'MonthlyCharges']], enc], axis=1)
assert 'Churn' not in X.columns
# <3> 划分：测试集占 30%，随机种子 42
X_train, X_test, y_train, y_test = ⟦train_test_split(X, y, test_size=0.3, random_state=42)⟧
print(len(X_train), len(X_test))"""),
("code", """# <4> 标准化：只在训练集上 fit，测试集只用 transform
scaler = StandardScaler()
Xs_train = ⟦scaler.fit_transform(X_train)⟧
Xs_test = ⟦scaler.transform(X_test)⟧
# <5> 训练随机森林（100 棵树，随机种子 42）并预测测试集
model = ⟦RandomForestClassifier(n_estimators=100, random_state=42)⟧
model.fit(Xs_train, y_train)
pred = ⟦model.predict(Xs_test)⟧
print('预测结果前 10 个:', pred[:10].tolist())"""),
("code", """# <6> 输出测试集准确率，结果为 acc（必须高于 0.6 才算合格）
acc = ⟦model.score(Xs_test, y_test)⟧
print('准确率:', round(acc, 3))
assert acc > 0.6
# 特征重要性（附加要求，人工评分）
imp = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
print('最重要的特征:', imp.index[0], round(imp.iloc[0], 3))
print('Day08 实训完成')"""),
]

TEST = [
("md", "# 08 限时测试 · Day08（30 分钟）\n" + NOTE + "\n\n数据 `data/day08_customers.csv`。补全 6 处，`assert` 全部通过为合格。"),
("code", PRE + """
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
tel = pd.read_csv('data/day08_customers.csv')
# 第1题：造出 One-Hot 编码列 enc
enc = ⟦pd.get_dummies(tel[['Contract']], prefix='Contract', dtype=int)⟧
# 第2题：造出特征表 X（tenure、MonthlyCharges 加编码列）
X = ⟦pd.concat([tel[['tenure', 'MonthlyCharges']], enc], axis=1)⟧
assert X.shape[1] >= 4"""),
("code", """# 第3题：标签 y（Yes 为 1）
y = ⟦(tel['Churn'] == 'Yes').astype(int)⟧
# 第4题：划分训练/测试集（25% 测试集，随机种子 1）
X_train, X_test, y_train, y_test = ⟦train_test_split(X, y, test_size=0.25, random_state=1)⟧
assert len(X_test) == 9"""),
("code", """# 第5题：训练随机森林（60 棵树，随机种子 1）
model = ⟦RandomForestClassifier(n_estimators=60, random_state=1)⟧
model.fit(X_train, y_train)
# 第6题：输出测试集准确率，结果为 acc，并断言高于 0.5
acc = ⟦model.score(X_test, y_test)⟧
print('准确率:', round(acc, 3))
assert acc > 0.5
print('Day08 测试完成')"""),
]


def customers_csv():
    header = "tenure,MonthlyCharges,Contract,Churn"
    rows = []
    for i in range(34):
        tenure = 1 + (i * 9) % 70
        charge = round(19 + (i * 4.9) % 68, 2)
        contract = ["Month-to-month", "One year", "Two year"][i % 3]
        churn = "Yes" if (tenure <= 12 and contract == "Month-to-month") or i % 13 == 0 else "No"
        rows.append(f"{tenure},{charge},{contract},{churn}")
    return "\n".join([header] + rows) + "\n"


DAY = {
    "id": "day08-sklearn", "module": "module1", "day": 8,
    "title": "One-Hot 编码、标准化、数据划分与随机森林", "difficulty": "进阶", "minutes": 260,
    "dest": "模块一专项训练/Day08_Scikit-learn",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE,
                  "07_独立实训": PRACTICE, "08_限时测试": TEST},
    "bugfix": (BUGS, FIXED),
    "practice": PRACTICE, "test": TEST,
    "extra_teacher": EXTRA_TEACHER,
    "data": {"day08_customers.csv": customers_csv()},
    "readme": "# Day08 · Scikit-learn 建模流程\n\n"
              "**今天学什么**：One-Hot 编码（get_dummies）、train_test_split、StandardScaler（只在训练集 fit）、"
              "RandomForestClassifier、feature_importances_、相关性热力图。\n\n"
              "**重点提醒**：标准化必须在划分之后做，并且只对训练集 `fit`，否则就是数据泄漏。\n\n"
              "**顺序（约 4.5 小时）**：01 讲解 → 03 函数名填空 → 04 参数填空 → 05 完整补全 → 06 错误修复 → 07 独立实训（完整建模）→ 08 限时测试。\n\n"
              "数据为合成教学数据（34 行，训练一个真实的随机森林模型）。\n",
}

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel, "gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
