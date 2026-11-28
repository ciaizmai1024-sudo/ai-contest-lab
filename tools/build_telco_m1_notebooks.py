"""Build 学生组模块一 (电信客户流失分析) notebooks, 样题流程版 (A).
Source markup: text inside ⟦ ⟧ is the answer of one blank (PDF blank <n>).
  teacher version -> answer kept; student version -> replaced with ____ (one blank per line).
Both versions have identical line structure, so tools/check_notebooks.py can fill and run them."""
import os
import re
import uuid

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

REL = "curriculum/releases/sample-student-m1-v1"
TEA = "teacher_resources/sample-student-m1-v1"
NOTE = ("> **校内功能复刻版**：依据2026年江苏省人工智能工程技术人员职业技能大赛学生组样题“模块一”任务要求制作。"
        "数据为**合成教学数据**（字段与样题一致，非官方原始数据集）。")

SETUP = '''import warnings
warnings.filterwarnings("ignore")
import io
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from IPython.display import display, Image
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

import logging
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei", "DejaVu Sans"]

def show_fig():
    """把当前图形显示在 Notebook 中"""
    buf = io.BytesIO()
    plt.gcf().savefig(buf, format="png", bbox_inches="tight")
    plt.close("all")
    display(Image(data=buf.getvalue()))
'''

STEPS = [
("## 步骤1：数据读取与初步探索（PDF 第2页）",
'''# 补全 <1>：使用 pandas 读取 CSV 文件 'WA_Fn-UseC_-Telco-Customer-Churn.csv'
df = ⟦pd.read_csv('WA_Fn-UseC_-Telco-Customer-Churn.csv')⟧
# 补全 <2>：打印数据框的形状（行数和列数）
print(⟦df.shape⟧)
# 补全 <3>：打印数据框的前几行（默认 5 行）
⟦df.head()⟧
# 补全 <4>：打印基本信息（列名、非空计数、数据类型）
⟦df.info()⟧'''),
("## 步骤2：数据质量分析（PDF 第2页）\n注意：`TotalCharges` 中有空格字符串，它不会被 isnull() 识别为缺失值。",
'''# 补全 <1>：计算数据集中每列的缺失值数量
missing = ⟦df.isnull().sum()⟧
# 补全 <2>：只显示有缺失值的列
print(⟦missing[missing > 0]⟧)
# 补全 <3>：检测 'TotalCharges' 列中空字符串（' '）的数量并打印
print(⟦(df['TotalCharges'] == ' ').sum()⟧)'''),
("## 步骤3：数据清洗（PDF 第3页）\n空字符串 → NaN → 数值类型 → 删除缺失行 → 删除 customerID。",
'''# 补全 <1>：将 'TotalCharges' 中的空字符串 ' ' 替换为 NaN
df['TotalCharges'] = ⟦df['TotalCharges'].replace(' ', np.nan)⟧
# 补全 <2>：将 'TotalCharges' 转换为数值类型
df['TotalCharges'] = ⟦pd.to_numeric(df['TotalCharges'])⟧
# 补全 <3>：删除所有包含缺失值的行
df = ⟦df.dropna()⟧
# 补全 <4>：删除 'customerID' 列（axis=1 表示列）
df = ⟦df.drop('customerID', axis=1)⟧
print('清洗后形状：', df.shape)'''),
("## 步骤4：IQR 异常值处理（PDF 第3页）\n"
 "先求 Q1、Q3，再求四分位距，然后按“1.5 倍四分位距”规则确定下限与上限（具体公式请回顾课程讲义）。"
 "保留下限与上限之间的数据。",
'''# 补全 <1>：需要进行异常值检测的数值列
num_cols = ⟦['tenure', 'MonthlyCharges', 'TotalCharges']⟧
for col in num_cols:
    # 补全 <2>：计算第一四分位数 Q1
    Q1 = ⟦df[col].quantile(0.25)⟧
    # 补全 <3>：计算第三四分位数 Q3
    Q3 = ⟦df[col].quantile(0.75)⟧
    # 补全 <4>：计算四分位距 IQR
    IQR = ⟦Q3 - Q1⟧
    # 补全 <5>：计算异常值下限 lower
    lower = ⟦Q1 - 1.5 * IQR⟧
    # 补全 <6>：计算异常值上限 upper
    upper = ⟦Q3 + 1.5 * IQR⟧
    # 补全 <7>：过滤数据框，保留大于等于下限且小于等于上限的正常值
    df = ⟦df[(df[col] >= lower) & (df[col] <= upper)]⟧
    print(f'{col}：下限={lower:.2f} 上限={upper:.2f} 剩余行数={len(df)}')'''),
("## 步骤5：特征工程（PDF 第3–4页）\n"
 "5.1 平均每月消费；5.2 服务数量；5.3 长期合同标记。",
'''# 5.1 补全 <1>：平均每月消费 AvgCharges = TotalCharges / (tenure + 1)
df['AvgCharges'] = ⟦df['TotalCharges'] / (df['tenure'] + 1)⟧
# 5.2 补全 <1>：服务列列表（共 9 项）
service_cols = ⟦['PhoneService', 'MultipleLines', 'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies']⟧
# 5.2 补全 <2>：统计每个客户在服务列中不等于 'No' 的服务数量（apply，axis=1 按行）
df['ServiceCount'] = ⟦df[service_cols].apply(lambda row: (row != 'No').sum(), axis=1)⟧
# 5.3 补全 <1>：合同不等于 'Month-to-month' 标记为 1，否则为 0（apply）
df['IsLongTerm'] = ⟦df['Contract'].apply(lambda x: 1 if x != 'Month-to-month' else 0)⟧
print(df[['AvgCharges', 'ServiceCount', 'IsLongTerm']].head())'''),
("## 步骤6：数据分布可视化（PDF 第4–5页）\n6.1 流失比例条形图；6.2 数值直方图；6.3 计数图；6.4 箱线图；"
 "6.5 交叉表与堆叠条形图；6.6 核密度图；6.7 服务数量箱线图。",
'''# 6.1 补全 <1>：计算 'Churn' 列中各类别的数量
churn_counts = ⟦df['Churn'].value_counts()⟧
# 6.1 补全 <2>：绘制条形图 bar，x 轴标签 ['No','Yes']，高度为 churn_counts 中的数值
⟦plt.bar(['No', 'Yes'], churn_counts.reindex(['No', 'Yes']).values)⟧
# 6.1 补全 <3>：设置 x 轴标签为 "Churn"
⟦plt.xlabel("Churn")⟧
# 6.1 补全 <4>：设置 y 轴标签为 "Count"
⟦plt.ylabel("Count")⟧
show_fig()'''),
("### 6.2 数值特征分布",
'''# 6.2 补全 <1>：选择 tenure、MonthlyCharges、TotalCharges 绘制直方图，图形大小 (10, 4)
⟦df[['tenure', 'MonthlyCharges', 'TotalCharges']].hist(figsize=(10, 4))⟧
# 6.2 补全 <2>：自动调整子图参数，避免重叠
⟦plt.tight_layout()⟧
show_fig()'''),
("### 6.3 类别特征分布：不同网络服务类型的流失人数",
'''# 6.3 补全 <1>：Seaborn 计数图，x 为 'InternetService'，按 'Churn' 分组，数据来自 df
⟦sns.countplot(x='InternetService', hue='Churn', data=df)⟧
show_fig()'''),
("### 6.4 流失 vs 月消费（箱线图）",
'''# 6.4 补全 <1>：Seaborn 箱线图，x 为 'Churn'，y 为 'MonthlyCharges'，数据来自 df
⟦sns.boxplot(x='Churn', y='MonthlyCharges', data=df)⟧
show_fig()'''),
("### 6.5 合同类型 vs 流失比例（交叉表 + 堆叠条形图）",
'''# 6.5 补全 <1>：pd.crosstab 按合同类型与流失情况分组，并按行归一化
ct = ⟦pd.crosstab(df['Contract'], df['Churn'], normalize='index')⟧
# 6.5 补全 <2>：堆叠条形图，图形大小宽 6、高 4
⟦ct.plot(kind='bar', stacked=True, figsize=(6, 4))⟧
show_fig()'''),
("### 6.6 在网时长 vs 流失（核密度估计）",
'''# 6.6 补全 <1>：Seaborn 核密度图 kdeplot，x 为 'tenure'，按 'Churn' 着色，填充区域 fill=True
⟦sns.kdeplot(data=df, x='tenure', hue='Churn', fill=True)⟧
show_fig()'''),
("### 6.7 服务数量 vs 流失（箱线图）",
'''# 6.7 补全 <1>：Seaborn 箱线图，x 为 'Churn'，y 为 'ServiceCount'，数据来自 df
⟦sns.boxplot(x='Churn', y='ServiceCount', data=df)⟧
show_fig()'''),
("## 步骤7：标签处理（PDF 第5页）",
'''# 补全 <1>：使用 map 将 'Churn' 中的 'No' 映射为 0，'Yes' 映射为 1，并重新赋值给 'Churn'
df['Churn'] = ⟦df['Churn'].map({'No': 0, 'Yes': 1})⟧
print(df['Churn'].value_counts())'''),
("## 步骤8：类别特征独热编码（PDF 第5页）",
'''# 补全 <1>：使用 pd.get_dummies 对 df 进行独热编码，结果重新赋值给 df
df = ⟦pd.get_dummies(df)⟧
print('编码后特征数：', df.shape[1])'''),
("## 步骤9：特征归一化（PDF 第5–6页）\n"
 "注意：样题流程是先标准化再划分（见步骤12）。工程规范版（B）将说明为何应只用训练集拟合标准化器，本版不展开。",
'''# 补全 <1>：从 df 中分离特征矩阵 X（排除 'Churn' 列）
X = ⟦df.drop('Churn', axis=1)⟧
# 补全 <2>：从 df 中分离目标变量 y（'Churn' 列）
y = ⟦df['Churn']⟧
# 补全 <3>：创建 StandardScaler 标准化对象
scaler = ⟦StandardScaler()⟧
# 补全 <4>：对 X 进行标准化拟合并转换，结果赋值给 X_scaled
X_scaled = ⟦scaler.fit_transform(X)⟧
print('X_scaled 形状：', X_scaled.shape)'''),
("## 步骤10：特征相关性热力图（PDF 第6页）",
'''# 补全 <1>：将 X_scaled 转为 DataFrame（列名为 X.columns）并计算相关性矩阵 corr
corr = ⟦pd.DataFrame(X_scaled, columns=X.columns).corr()⟧
# 补全 <2>：Seaborn 热力图 heatmap，数据为 corr，颜色映射 'coolwarm'，中心值为 0
⟦sns.heatmap(corr, cmap='coolwarm', center=0)⟧
show_fig()'''),
("## 步骤11：标准化前后对比（PDF 第6页）",
'''plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
plt.title('标准化前 MonthlyCharges')
# 补全 <1>：第一个子图，标准化前 'MonthlyCharges' 的直方图，bins=30
⟦plt.hist(df['MonthlyCharges'], bins=30)⟧
plt.subplot(1, 2, 2)
plt.title('标准化后 MonthlyCharges')
# 补全 <2>：第二个子图，数据来源 X_scaled 中的 'MonthlyCharges' 列，bins=30
⟦plt.hist(X_scaled[:, X.columns.get_loc('MonthlyCharges')], bins=30)⟧
show_fig()'''),
("## 步骤12：数据集划分（PDF 第6页）\n测试集比例 0.2，随机种子 42，按 y 分层抽样。",
'''X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y,
    # 补全 <1>：测试集比例 0.2
    test_size=⟦0.2⟧,
    # 补全 <2>：随机种子 42
    random_state=⟦42⟧,
    # 补全 <3>：分层抽样，保持 y 的类别比例
    stratify=⟦y⟧)
print('训练集：', X_train.shape, '测试集：', X_test.shape)'''),
("## 步骤13：随机森林特征重要性（PDF 第6–7页）",
'''# 补全 <1>：创建随机森林分类器对象（random_state=42）
rf = ⟦RandomForestClassifier(random_state=42)⟧
# 补全 <2>：使用训练集拟合模型
⟦rf.fit(X_train, y_train)⟧
# 补全 <3>：获取训练后的特征重要性
importances = ⟦rf.feature_importances_⟧
# 补全 <4>：使用 np.argsort 排序，取最重要的前 10 个特征的索引（降序）
indices = ⟦np.argsort(importances)[::-1][:10]⟧
plt.figure(figsize=(8, 5))
# 补全 <5>：水平条形图 barh，y 轴为索引范围 range(len(indices))，x 轴为 importances[indices]
⟦plt.barh(range(len(indices)), importances[indices])⟧
# 补全 <6>：设置 y 轴刻度标签为对应的特征名称（X.columns 与 indices）
⟦plt.yticks(range(len(indices)), X.columns[indices])⟧
plt.title('随机森林 Top10 特征重要性')
show_fig()'''),
]


def render(src, teacher):
    if teacher:
        return re.sub(r"⟦(.*?)⟧", r"\1", src)
    out = []
    for line in src.split("\n"):
        n = len(re.findall(r"⟦(.*?)⟧", line))
        assert n <= 1, f"more than one blank on a line: {line}"
        out.append(re.sub(r"⟦(.*?)⟧", "____", line))
    return "\n".join(out)


def build(path, teacher):
    cells = [new_markdown_cell(
        "# 模块一：电信客户流失数据分析（样题流程版 A）\n\n" + NOTE +
        "\n\n**任务**：补全各步骤中的 `____`（或注释标注的 <n> 处代码），完成数据读取、清洗、异常值处理、特征工程、"
        "可视化、编码、标准化、数据划分及随机森林特征重要性分析。\n\n"
        "**工作目录**：本 Notebook 与 `data/` 文件夹须保持在同一目录。"
        + ("\n\n【教师版：含全部答案，严禁发给学生】" if teacher else "")),
        new_code_cell(SETUP)]
    for md, code in STEPS:
        cells.append(new_markdown_cell(md))
        cells.append(new_code_cell(render(code, teacher)))
    cells.append(new_markdown_cell(
        "## 完成检查\n"
        "- 清洗后应删除 customerID，TotalCharges 为数值类型。\n"
        "- 运行成功后应看到 Top10 特征重要性条形图。\n"
        "- 若出错，请先看最后一行错误信息：`KeyError` 通常是列名拼写不一致；`ValueError` 多为字符串未转换为数值。"))
    nb = new_notebook(cells=cells, metadata={
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "ai_contest": {"release": "sample-student-m1-v1", "version": "teacher" if teacher else "student"}})
    for c in nb.cells:
        c["id"] = uuid.uuid4().hex[:8]
    nbformat.validate(nb)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    nbformat.write(nb, path)
    print("wrote", path)


if __name__ == "__main__":
    build(os.path.join(REL, "模块一_电信客户流失分析_学生版.ipynb"), teacher=False)
    build(os.path.join(TEA, "模块一_电信客户流失分析_教师答案.ipynb"), teacher=True)
