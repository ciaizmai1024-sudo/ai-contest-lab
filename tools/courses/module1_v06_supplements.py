"""Student-visible V2 lesson supplements. These contain teaching examples, not hidden answers."""
SUPPLEMENTS={
'day02-pandas-v1':[
('md',"""## V2加讲：CSV读入和表格类型
为什么需要：模型任务通常先把CSV读成表。日常像把纸质成绩表放进电子表格，先核对列数/列名再计算。
`pd.read_csv(filepath, sep=',', header='infer', encoding=None)`返回DataFrame；sep默认逗号，header默认把第一行作为列名。中文文件按来源指定encoding。`df.shape`返回(行,列)二元组；`head(n=5)`返回前n行DataFrame，默认5；`info()`打印类型/非空数并返回None；`describe()`返回数值列统计表。
竞赛用途：读入后先核对shape和列名，防止路径/分隔符错导致整张表错位。"""),
('code',"""import pandas as pd
v2_df = pd.read_csv('data/day02_students.csv', sep=',', header='infer', encoding='utf-8')
print('行列:', v2_df.shape)
print('前三行:', v2_df.head(3))
print('math类型:', v2_df['math'].dtype)
print('单列/仍为表:', type(v2_df['math']).__name__, v2_df[['math']].shape)"""),
('md',"""### 逐行读与即时检查
第一行代码读文件并推断表头；`shape`帮助检查行列数；`head(3)`只展示前三行；`df['math']`取Series，而`df[['math']]`保留DataFrame二维形状。
路径不存在会触发FileNotFoundError；sep与实际文件不一致会读出错误列数。试把sep改成分号，运行后比较shape，再恢复逗号。"""),
('code',"""try:
    pd.read_csv('data/no_such_file.csv', encoding='utf-8')
except FileNotFoundError as err:
    print(type(err).__name__, '检查当前目录和文件名')"""),
],
'day03-data-cleaning':[
('md',"""## V2加讲：缺失、转换失败和重复行
现实数据的“缺考”“未知”先是文字，不会自动变成缺失值。本文件chinese列还带“分”后缀，需先用`.str.replace('分','',regex=False)`清掉单位，再用`replace`把“缺考”变`pd.NA`，最后用`pd.to_numeric(series, errors='raise')`转数值；errors默认raise，改为`'coerce'`时无法解析的文本变NaN。
`dropna(subset=['english'])`返回english非缺失行；`fillna(value)`返回填补后的数据；`drop_duplicates(subset=['id'], keep='first')`按id去重，keep默认first。`DataFrame.apply(func, axis=0)`默认沿每列调用func，返回同形状结果；这里用于逐列转数值。`astype(int)`只适用于没有NaN且值可转换的列。
竞赛用途：清洗前先数缺失/错误格式，清洗后再检查行数；不要默默丢掉样本。"""),
('code',"""import pandas as pd
v2_dirty = pd.read_csv('data/day03_scores.csv')
print('原始缺失:', v2_dirty.isna().sum().to_dict())
v2_dirty['chinese'] = v2_dirty['chinese'].str.replace('分', '', regex=False)
v2_dirty['chinese'] = v2_dirty['chinese'].replace('缺考', pd.NA)
v2_dirty['chinese'] = pd.to_numeric(v2_dirty['chinese'], errors='coerce')
assert v2_dirty['chinese'].notna().sum() > 0
print('转换后缺失:', int(v2_dirty['chinese'].isna().sum()), '可用成绩:', int(v2_dirty['chinese'].notna().sum()))
v2_clean = v2_dirty.drop_duplicates(subset=['id'], keep='first')
v2_numeric = v2_clean[['math','english','chinese','time']].apply(pd.to_numeric, errors='coerce')
v2_imputed = v2_numeric.fillna(v2_numeric.median())
assert not v2_imputed.isna().any().any()
print('去重后行数:', len(v2_clean), '填补后缺失数:', int(v2_imputed.isna().sum().sum()))"""),
('md',"""### 错误演示与修复
`pd.to_numeric(['80分'], errors='raise')`会产生ValueError；用`errors='coerce'`后该值为NaN，再由明确的数据规则决定删除或填补。只在清洗后确认列无缺失，才转成int。即时题：若重复ID要保留最后一次，keep参数应怎样改？"""),
('code',"""try:
    pd.to_numeric(pd.Series(['80分']), errors='raise')
except ValueError as err:
    print(type(err).__name__, '不能直接解析成数字')
print(pd.to_numeric(pd.Series(['80分']), errors='coerce').isna().tolist())"""),
],
'day04-boolean-iqr':[
('md',"""## V2加讲：布尔筛选与IQR异常值
布尔条件像逐行打勾：`amount > 100`返回True/False Series，`df[mask]`只保留True行；两个条件用`&`/`|`连接且每个条件要加括号。
`quantile(q=0.5)`默认取中位数；Q1用q=.25，Q3用q=.75，返回标量。IQR=Q3-Q1，下界=Q1-1.5×IQR，上界=Q3+1.5×IQR；正常值必须同时>=下界且<=上界。
`sort_values(by, ascending=True)`返回按列排序的新DataFrame；降序设置ascending=False。竞赛中IQR用于统一异常值规则，先展示边界再过滤。"""),
('code',"""import pandas as pd
v2_money = pd.read_csv('data/day04_money.csv')
s=v2_money['amount']
q1=s.quantile(.25); q3=s.quantile(.75); iqr=q3-q1
low=q1-1.5*iqr; high=q3+1.5*iqr
clean=v2_money[(s>=low)&(s<=high)]
print('边界:',round(low,2),round(high,2),'保留行:',len(clean),'总行:',len(v2_money))"""),
('md',"""### 逐步检查边界
分别查看q1、q3、low、high；如果只用`amount <= high`，低端异常值没有过滤。不要将阈值条件写成Python的`and`作用于整列；那会抛ambiguous truth value错误，应使用带括号的`&`。即时题：边界值恰等于low或high是否保留？"""),
],
'day05-feature-engineering':[
('md',"""## V2加讲：apply、lambda与map的输入输出
新特征就是把原始列转换成模型/分析需要的列。Series的`apply(func)`逐个值调用函数并返回新Series；DataFrame的`apply(func, axis=0)`默认按列，`axis=1`按行。`lambda x: expression`是单表达式函数，表达式结果就是返回值。
`Series.map(arg)`用字典/函数映射，返回Series；字典缺少某个键时结果为NaN，不会自动保留原文。`Series.str.split(sep)`返回分段结果；`.str.contains(pat)`返回布尔值；`.str.strip()`去两端空格。
竞赛样题用apply(axis=1)统计服务数量；逐行读清楚r是什么，再选axis。"""),
('code',"""import pandas as pd
v2_orders=pd.read_csv('data/day05_orders.csv')
v2_orders['amount']=v2_orders['qty']*v2_orders['unit_price']
v2_orders['size']=v2_orders['amount'].apply(lambda amount:'大额' if amount>=200 else '小额')
v2_orders['city']=v2_orders['store'].str.split('-').str[0]
v2_orders['channel_name']=v2_orders['channel'].map({'M':'门店','W':'网店'})
print(v2_orders[['amount','size','city','channel_name']].head(3))"""),
('md',"""### 边界和异常
样例金额恰等于200应归“大额”（条件是>=，不是>）。map遇到未知编码产生NaN，先检查`isna().sum()`；不要把字符串'1'当数字键1。即时题：把判定阈值改为100后，哪些订单类别会变化？"""),
],
'day06-matplotlib':[
('md',"""## V2加讲：从数据列到图形
`plt.figure(figsize=(6,3))`创建画布，figsize单位英寸；`plt.bar(x,height)`返回BarContainer；`plt.hist(x,bins=10)`返回计数/边界/图块，bins默认10。
`plt.plot(x,y,marker=None)`画折线，marker='o'显示点；`plt.xlabel/ylabel/title`添加说明；`plt.xticks(rotation=45)`旋转类别标签；`plt.savefig(path)`保存当前图。
先对原始sales按month汇总，再画趋势；图的横纵轴单位必须写清。`show()`显示图，不负责保存。"""),
('code',"""import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
v2_sales=pd.read_csv('data/day06_sales.csv')
month_total=v2_sales.groupby('month')['amount'].sum()
fig,ax=plt.subplots(figsize=(6,3))
ax.plot(month_total.index,month_total.values,marker='o')
ax.set(xlabel='月份',ylabel='金额',title='月销售额趋势')
print('月数:',len(month_total),'图形类型:',type(fig).__name__)
plt.close(fig)"""),
('md',"""### 参数对结果的影响
把figsize宽度加倍，画布变宽；把bins从10改成20，直方图柱数增多但每柱样本更少。保存输出时用新的文件名，避免覆盖已有图片。典型错误是x和y长度不同，Matplotlib会报ValueError。"""),
],
'day07-seaborn':[
('md',"""## V2加讲：计数、分组和比例不是同一张图
`countplot(data=df,x='Contract',hue='Churn')`统计合同类别行数，并按Churn分颜色；它显示人数，不自动变成百分比。
`pd.crosstab(index,columns,normalize=None)`返回频数DataFrame；`normalize='index'`使每行和为1，表示组内比例。`sns.heatmap(table,annot=True,fmt='.2f')`在格子中显示两位小数。
`boxplot(x=类别,y=数值)`比较中位数与离散程度；不能只凭箱线图说因果。"""),
('code',"""import pandas as pd
import seaborn as sns
v2_tel=pd.read_csv('data/day07_telco.csv')
counts=pd.crosstab(v2_tel['Contract'],v2_tel['Churn'])
ratio=pd.crosstab(v2_tel['Contract'],v2_tel['Churn'],normalize='index')
print('人数表行和:',counts.sum(axis=1).tolist())
print('比例表行和:',ratio.sum(axis=1).round(4).tolist())
print('样本合同:',v2_tel['Contract'].unique().tolist())"""),
('md',"""### 检查图表结论
如果只想回答“多少人”，看countplot/计数表；若要比较各合同内流失占比，使用normalize='index'。即时题：各合同人数差异很大时，为什么直接比较count可能误导？"""),
],
'day08-sklearn':[
('md',"""## V2加讲：训练/测试分工与数据泄漏
`train_test_split(X,y,test_size=.25,random_state=1,stratify=y)`返回四份数据；test_size比例留给最终测试，stratify保持类别比例。
`StandardScaler()`创建标准化器；`fit_transform(X_train)`用训练集估计均值/标准差并转换；`transform(X_test)`复用训练参数，不在测试集重新fit。
`RandomForestClassifier(n_estimators=60,random_state=1)`创建多棵决策树；fit训练，predict输出类别数组，score返回准确率float。`confusion_matrix(y_true,y_pred,labels=[0,1])`返回2×2计数数组，行是真实类别、列是预测类别。测试集只用于最终评估，不调参。"""),
('code',"""import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
v2_tel=pd.read_csv('data/day08_customers.csv')
y=(v2_tel['Churn']=='Yes').astype(int)
X=pd.concat([v2_tel[['tenure','MonthlyCharges']],pd.get_dummies(v2_tel[['Contract']],prefix='Contract',dtype=int)],axis=1)
X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.25,random_state=1,stratify=y)
scaler=StandardScaler();X_train_s=scaler.fit_transform(X_train);X_test_s=scaler.transform(X_test)
model=RandomForestClassifier(n_estimators=20,random_state=1).fit(X_train_s,y_train)
v2_pred=model.predict(X_test_s)
print('行数:',len(X_train_s),len(X_test_s),'准确率:',round(model.score(X_test_s,y_test),3))
print('标签顺序[0,1]的混淆矩阵:')
print(confusion_matrix(y_test,v2_pred,labels=[0,1]))"""),
('md',"""### 常见泄漏与诊断
若先对整个X调用fit_transform再划分，测试集均值/标准差进入训练流程，评估不再独立；应先划分再fit。One-Hot的类别列可以作为输入，目标Churn及其复制列不可以放进X。这里的数据是合成数据，分数仅验证流程，不说明现实泛化。"""),
],
}
