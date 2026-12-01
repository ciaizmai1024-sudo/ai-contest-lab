#!/usr/bin/env python3
"""Add explicitly separated official-order replay and leakage-safe practice lessons to staging Day09."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
RELEASE=ROOT/'staging/v06/official-sample-alignment/curriculum/releases/day09-module1-mock-v2-inline'

def write_nb(path,release,cells):
    nb={'cells':[], 'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'ai_contest':{'release':release,'version':'v06-preview','module':'module1','day':9}},'nbformat':4,'nbformat_minor':5}
    import hashlib
    for kind,source in cells:
        cell={'cell_type':kind,'id':hashlib.sha256((release+source).encode()).hexdigest()[:8],'metadata':{},'source':source}
        if kind=='code':cell.update(execution_count=None,outputs=[])
        nb['cells'].append(cell)
    path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')


def build():
    if not RELEASE.exists():raise FileNotFoundError(RELEASE)
    rid='day09-module1-mock-v2-inline'
    official='''# Day09A｜官方13步顺序复刻（练习，不是工程建议）

本页依据学生组样题PDF第2–6页按原始步骤顺序复刻，使用课程合成数据，不代替原始竞赛包。特别注意：官方步骤先在完整X上fit_transform，再切分；这会造成测试信息泄漏。本页只用于识别官方任务顺序，不能把此顺序当成真实项目最佳实践。完成后必须继续运行Day09B比较正确流程。

官方点：读取/探索、缺失统计、空白清洗、IQR、AvgCharges/ServiceCount/IsLongTerm、七类图、标签map、get_dummies、StandardScaler、相关热图、标准化前后直方图、test_size=.2/random_state=42/stratify、RandomForest与前10重要特征。'''
    official_code='''import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# Step 1: read and inspect
src='data/day09_customers.csv'; df=pd.read_csv(src)
print('1 shape/head/info'); print(df.shape); display(df.head()); df.info()
# Step 2: quality report
print('2 missing'); print(df.isna().sum()); print('blank TotalCharges:',int((df['TotalCharges'].astype(str).str.strip()=='').sum()))
# Step 3: clean TotalCharges and remove missing/id
s=df['TotalCharges'].replace(['NA',' '],np.nan)
df['TotalCharges']=pd.to_numeric(s,errors='coerce'); df=df.dropna().drop(columns=['customerID'])
# Step 4: official IQR bounds for each listed numeric column, inclusive filtering
numeric_cols=['tenure','MonthlyCharges','TotalCharges']
for col in numeric_cols:
    q1=df[col].quantile(.25); q3=df[col].quantile(.75); iqr=q3-q1
    lower=q1-1.5*iqr; upper=q3+1.5*iqr
    df=df[(df[col]>=lower)&(df[col]<=upper)]
# Step 5: exact official feature rules
service_cols=['PhoneService','MultipleLines','InternetService','OnlineSecurity','OnlineBackup','DeviceProtection','TechSupport','StreamingTV','StreamingMovies']
df['AvgCharges']=df['TotalCharges']/(df['tenure']+1)
df['ServiceCount']=df[service_cols].apply(lambda row:(row!='No').sum(),axis=1)
df['IsLongTerm']=df['Contract'].apply(lambda value:0 if value=='Month-to-month' else 1)
# Step 6: visualizations (interactive inline output)
churn_counts=df['Churn'].value_counts().reindex(['No','Yes'],fill_value=0)
plt.figure(); plt.bar(['No','Yes'],churn_counts.values); plt.xlabel('Churn'); plt.ylabel('Count'); plt.show()
df[['tenure','MonthlyCharges','TotalCharges']].hist(figsize=(10,4)); plt.tight_layout(); plt.show()
sns.countplot(x='InternetService',hue='Churn',data=df); plt.show()
sns.boxplot(x='Churn',y='MonthlyCharges',data=df); plt.show()
rate=pd.crosstab(df['Contract'],df['Churn'],normalize='index'); rate.plot(kind='bar',stacked=True,figsize=(6,4)); plt.show()
sns.kdeplot(x='tenure',hue='Churn',data=df,fill=True); plt.show()
sns.boxplot(x='Churn',y='ServiceCount',data=df); plt.show()
# Steps 7–8: label and one-hot encoding
df['Churn']=df['Churn'].map({'No':0,'Yes':1}); df=pd.get_dummies(df,dtype=int)
# Step 9: deliberate official-order replay: scaling happens before split (LEAKAGE)
X=df.drop(columns=['Churn']); y=df['Churn']; scaler=StandardScaler(); X_scaled=scaler.fit_transform(X)
# Step 10: correlations; Step 11: before/after distributions
X_scaled_df=pd.DataFrame(X_scaled,columns=X.columns,index=X.index); corr=X_scaled_df.corr(); sns.heatmap(corr,cmap='coolwarm',center=0); plt.show()
fig,axes=plt.subplots(1,2); axes[0].hist(X['MonthlyCharges'],bins=30); axes[1].hist(X_scaled_df['MonthlyCharges'],bins=30); plt.show()
# Step 12: split after scaling only to reproduce the official written order
Xtr,Xte,ytr,yte=train_test_split(X_scaled,y,test_size=.2,random_state=42,stratify=y)
# Step 13: model and top-ten feature importance
model=RandomForestClassifier(n_estimators=40,random_state=42).fit(Xtr,ytr)
importance=model.feature_importances_; indices=np.argsort(importance)[-10:]
plt.barh(range(len(indices)),importance[indices]); plt.yticks(range(len(indices)),X.columns[indices]); plt.show()
print('Official-order replay finished. This metric is not an unbiased estimate: scaler saw all rows before split.')'''
    engineering='''# Day09B｜正确工程实践（保留官方任务点，修复数据泄漏）

本页仍执行样题的特征/标签任务，但训练/测试切分在Scaler之前。所有预处理参数只由训练集拟合，测试集只transform；重复目标标签和ID不得作为X。此页是建议的真实建模顺序，与Day09A的“原文顺序复刻”明确分开。'''
    engineering_code='''import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

# Steps 1–3: same official read/quality/cleaning requirements
df=pd.read_csv('data/day09_customers.csv')
print('shape/head/info',df.shape); display(df.head()); df.info()
print('missing',df.isna().sum())
df['TotalCharges']=pd.to_numeric(df['TotalCharges'].replace(['NA',' '],np.nan),errors='coerce')
df=df.dropna().drop(columns=['customerID'])
# Step 4: official inclusive IQR filtering
for col in ['tenure','MonthlyCharges','TotalCharges']:
    q1=df[col].quantile(.25); q3=df[col].quantile(.75); iqr=q3-q1
    lower=q1-1.5*iqr; upper=q3+1.5*iqr
    df=df[(df[col]>=lower)&(df[col]<=upper)]
# Step 5: retain all three official feature rules
services=['PhoneService','MultipleLines','InternetService','OnlineSecurity','OnlineBackup','DeviceProtection','TechSupport','StreamingTV','StreamingMovies']
df['AvgCharges']=df['TotalCharges']/(df['tenure']+1)
df['ServiceCount']=df[services].apply(lambda row:(row!='No').sum(),axis=1)
df['IsLongTerm']=df['Contract'].apply(lambda value:0 if value=='Month-to-month' else 1)
# Step 6: same visual tasks; figures remain inline in Jupyter
counts=df['Churn'].value_counts().reindex(['No','Yes'],fill_value=0)
plt.bar(['No','Yes'],counts.values); plt.xlabel('Churn'); plt.ylabel('Count')
df[['tenure','MonthlyCharges','TotalCharges']].hist(figsize=(10,4)); plt.tight_layout()
plt.figure(); sns.countplot(x='InternetService',hue='Churn',data=df)
plt.figure(); sns.boxplot(x='Churn',y='MonthlyCharges',data=df)
rate=pd.crosstab(df['Contract'],df['Churn'],normalize='index'); rate.plot(kind='bar',stacked=True,figsize=(6,4))
plt.figure(); sns.kdeplot(x='tenure',hue='Churn',data=df,fill=True)
plt.figure(); sns.boxplot(x='Churn',y='ServiceCount',data=df)
# Steps 7–8: labels and one-hot encoding
df['Churn']=df['Churn'].map({'No':0,'Yes':1}); df=pd.get_dummies(df,dtype=int)
y=df['Churn']; X=df.drop(columns=['Churn'])
assert not {'Churn','Churn_No','Churn_Yes','ChurnFlag'} & set(X.columns)
# Leakage-safe order: split raw features first; only fit scaler on training data
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
scaler=StandardScaler(); Xtr_s=scaler.fit_transform(Xtr); Xte_s=scaler.transform(Xte)
# Step 10: correlation heatmap from training-only standardized data
Xtr_s_df=pd.DataFrame(Xtr_s,columns=X.columns,index=Xtr.index); corr=Xtr_s_df.corr()
plt.figure(); sns.heatmap(corr,cmap='coolwarm',center=0)
# Step 11: compare distributions using training rows only
fig,axes=plt.subplots(1,2); axes[0].hist(Xtr['MonthlyCharges'],bins=30); axes[1].hist(Xtr_s_df['MonthlyCharges'],bins=30)
# Step 13: train only on train split and show top ten importance
model=RandomForestClassifier(n_estimators=40,random_state=42).fit(Xtr_s,ytr)
importance=model.feature_importances_; indices=np.argsort(importance)[-10:]
plt.figure(); plt.barh(range(len(indices)),importance[indices]); plt.yticks(range(len(indices)),X.columns[indices])
print('train/test',Xtr.shape,Xte.shape,'test accuracy',round(model.score(Xte_s,yte),3))
assert len(Xtr_s)==len(ytr) and len(Xte_s)==len(yte)
# Assert all data/model invariants before emitting any figure.
plt.show()'''
    write_nb(RELEASE/'02A_官方13步复刻.ipynb',rid,[('markdown',official),('code',"%matplotlib inline\n"+official_code)])
    write_nb(RELEASE/'02B_无泄漏工程流程.ipynb',rid,[('markdown',engineering),('code',"%matplotlib inline\n"+engineering_code)])
    p=ROOT/'staging/v06/official-sample-alignment/curriculum/manifest.json'
    m=json.loads(p.read_text(encoding='utf-8'))
    entry=next(r for r in m['releases'] if r['release_id']==rid)
    entry['notebooks']=sorted(f.name for f in RELEASE.glob('*.ipynb'))
    sys.path.insert(0,str(ROOT/'shared'));import course_manifest
    entry['checksum']=course_manifest.tree_checksum(str(RELEASE))
    p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return RELEASE

if __name__=='__main__':print(build())
