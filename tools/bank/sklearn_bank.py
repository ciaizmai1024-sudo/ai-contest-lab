"""题库 · Scikit-learn 20 题 (对应 Day08 / Day09)."""
from common import PRE, q

SK = ("from sklearn.model_selection import train_test_split\n"
      "from sklearn.preprocessing import StandardScaler\n"
      "from sklearn.ensemble import RandomForestClassifier\n"
      "from sklearn.metrics import accuracy_score\n")
D = ("df = pd.DataFrame({'tenure': [3, 24, 8, 40, 15, 60, 5, 30, 12, 20,\n"
     "                            2, 45, 9, 18, 50, 7, 33, 11, 27, 6],\n"
     "                   'amount': [30, 80, 20, 90, 55, 95, 25, 70, 40, 60,\n"
     "                             28, 88, 35, 58, 92, 26, 75, 42, 66, 22],\n"
     "                   'Churn': ['是', '否', '是', '否', '否', '否', '是', '否', '是', '否',\n"
     "                            '是', '否', '是', '否', '否', '是', '否', '是', '否', '是']})")

Q = [
q("sk-01", 8, "sklearn/特征与标签", "blank", PRE + D + """
y = (df['Churn'] == '是').astype(____)
print(sorted(y.unique().tolist()))""", "int", expected="[0, 1]", accepted=["int"], why="转成 0/1 标签"),
q("sk-02", 8, "sklearn/特征与标签", "output", PRE + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
print(X.shape, y.shape)""", "(20, 2) (20,)", why="X 是二维, y 是一维"),
q("sk-03", 8, "sklearn/特征与标签", "blank", PRE + D + """
y = (df['Churn'] == '是').astype(int)
X = df.drop(____=['Churn'])
print(X.columns.tolist())""", "columns", expected="['tenure', 'amount']", accepted=["columns"],
  why="标签列不能留在特征里"),
q("sk-04", 8, "sklearn/One-Hot", "blank", PRE + """
df = pd.DataFrame({'c': ['大', '小', '大']})
enc = pd.____(df, dtype=int)
print(enc.columns.tolist())""", "get_dummies", expected="['c_大', 'c_小']", accepted=["get_dummies"],
  why="One-Hot 编码"),
q("sk-05", 8, "sklearn/One-Hot", "output", PRE + """
df = pd.DataFrame({'c': ['a', 'b']})
print(pd.get_dummies(df, dtype=int).values.tolist())""", "[[1, 0], [0, 1]]", why="每个类别一列 0/1"),
q("sk-06", 8, "sklearn/One-Hot", "blank", PRE + """
df = pd.DataFrame({'c': ['a', 'b']})
enc = pd.get_dummies(df, prefix=____, dtype=int)
print(enc.columns.tolist())""", "'c'", expected="['c_a', 'c_b']", accepted=["'c'", '"c"'],
  why="prefix 给编码列加前缀"),
q("sk-07", 8, "sklearn/划分", "output", PRE + SK + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
print(len(Xtr), len(Xte))""", "15 5", why="25% 做测试集"),
q("sk-08", 8, "sklearn/划分", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=____, random_state=1)
assert len(Xte) == 4
print('ok')""", "0.2", expected="ok", accepted=["0.2", "4"], why="test_size 控制测试集比例"),
q("sk-09", 8, "sklearn/划分", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
a = train_test_split(X, y, test_size=0.3, random_state=____)[1].shape[0]
b = train_test_split(X, y, test_size=0.3, random_state=7)[1].shape[0]
assert a == b
print('ok')""", "7", expected="ok", accepted=["7"], why="同样的 random_state 结果可重复"),
q("sk-10", 8, "sklearn/划分", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=3, stratify=____)
assert int(ytr.mean()) in (0, 1) and abs((yte.mean() - y.mean())) < 0.15
print('ok')""", "y", expected="ok", accepted=["y"], why="分层抽样保持类别比例"),
q("sk-11", 8, "sklearn/标准化", "output", PRE + SK + """
X = [[10.0], [20.0], [30.0]]
Xs = StandardScaler().fit_transform(X)
print(round(float(Xs.mean()), 6))""", "0.0", why="标准化后均值为 0"),
q("sk-12", 8, "sklearn/标准化", "output", PRE + SK + """
X = [[10.0], [20.0], [30.0]]
Xs = StandardScaler().fit_transform(X)
print(round(float(Xs.std()), 4))""", "1.0", why="标准化后 std=1（pandas 的 std 是样本标准差，不同）", level="进阶"),
q("sk-13", 8, "sklearn/标准化", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']].astype(float)
scaler = StandardScaler()
Xtr_s = scaler.____(X)
assert round(float(Xtr_s.mean()), 6) == 0.0
print('ok')""", "fit_transform", expected="ok", accepted=["fit_transform"], why="fit_transform 拟合并转换"),
q("sk-14", 8, "sklearn/标准化", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']].astype(float)
scaler = StandardScaler()
scaler.fit(X.iloc[:15])
Xte_s = scaler.____(X.iloc[15:])     # 测试集只能 transform
assert len(Xte_s) == 5
print('ok')""", "transform", expected="ok", accepted=["transform"], why="测试集不能重新 fit"),
q("sk-15", 8, "sklearn/泄漏", "output", PRE + SK + D + """
X = df[['tenure', 'amount']].astype(float)
full = StandardScaler().fit_transform(X)
print(round(abs(float(full.mean())), 6), round(float(StandardScaler().fit(X.iloc[:15]).transform(X.iloc[15:]).mean()), 3))""",
  "0.0 -0.389", why="在全量上 fit 会把测试集信息混进训练(数据泄漏)", level="进阶"),
q("sk-16", 8, "sklearn/建模", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
model = RandomForestClassifier(n_estimators=____, random_state=42)
model.fit(X, y)
assert len(model.estimators_) == 10
print('树的数量:', len(model.estimators_))""", "10", expected="树的数量: 10", accepted=["10"],
  why="n_estimators 是树的数量"),
q("sk-17", 8, "sklearn/建模", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
model = RandomForestClassifier(n_estimators=20, random_state=42)
model.____(X, y)
print(round(float(model.score(X, y)), 3))""", "fit", expected="1.0", accepted=["fit"],
  why="先 fit 才能预测"),
q("sk-18", 8, "sklearn/评估", "output", PRE + SK + """
y_true = [1, 0, 1, 1, 0]
y_pred = [1, 0, 0, 1, 0]
print(accuracy_score(y_true, y_pred))""", "0.8", why="准确率 = 对的比例"),
q("sk-19", 8, "sklearn/评估", "blank", PRE + SK + """
y_true = [1, 0, 1, 1]
y_pred = [1, 0, 0, 1]
acc = accuracy____(y_true, y_pred)
assert acc == 0.75
print('准确率:', acc)""", "_score", expected="准确率: 0.75", accepted=["_score"],
  why="accuracy_score 来自 sklearn.metrics"),
q("sk-20", 8, "sklearn/特征重要性", "blank", PRE + SK + D + """
X = df[['tenure', 'amount']]
y = (df['Churn'] == '是').astype(int)
model = RandomForestClassifier(n_estimators=30, random_state=42).fit(X, y)
imp = model.____
assert abs(sum(imp) - 1.0) < 1e-9
print('两项重要性之和:', round(sum(imp), 3))""", "feature_importances_", expected="两项重要性之和: 1.0",
  accepted=["feature_importances_"], why="特征重要性加起来等于 1(没有括号)"),
]
