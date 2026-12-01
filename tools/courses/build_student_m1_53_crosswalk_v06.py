#!/usr/bin/env python3
"""Crosswalk the 53 student-group Module1 PDF blanks to the official sample notebook cells."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'curriculum/releases/sample-student-m1-v1/模块一_电信客户流失分析_学生版.ipynb'
OUT=ROOT/'reports/v06/student_module1_53_point_mapping.json'
# Ordered from the PDF; no inferred parameter is represented as directly specified.
TASKS=[
(1,0,2,'读取指定CSV文件WA_Fn-UseC_-Telco-Customer-Churn.csv。',['pandas.read_csv'],['filepath'],['CSV path']),
(1,0,2,'打印DataFrame的行数和列数。',['DataFrame.shape'],[],['DataFrame']),
(1,0,2,'打印前几行，默认5行。',['DataFrame.head'],['n defaults to 5'],['DataFrame']),
(1,0,2,'输出列名、非空计数和数据类型基本信息。',['DataFrame.info'],[],['DataFrame']),
(2,0,2,'计算每列缺失值数量。',['DataFrame.isnull','DataFrame.sum'],[],['NaN semantics']),
(2,0,2,'仅显示缺失数大于0的列。',['boolean Series filtering'],['count > 0'],['missing count']),
(2,0,2,"统计TotalCharges列中空字符串' '的数量。",['Series.str.count','Series.eq','Series.sum'],["literal blank ' '"],['string missing differs from NaN']),
(3,0,2,"将TotalCharges中的空字符串' '替换为NaN。",['Series.replace'],["to_replace=' '","value=np.nan"],['replace']),
(3,0,2,'将TotalCharges列转换为数值类型。',['pandas.to_numeric'],['column TotalCharges'],['numeric conversion']),
(3,0,2,'删除任何含缺失值的行。',['DataFrame.dropna'],['default rows / axis=0'],['missing values']),
(3,0,2,'删除customerID列，axis=1表示列。',['DataFrame.drop'],["labels='customerID'",'axis=1'],['axis']),
(4,0,2,"定义异常检测数值列，恰为tenure、MonthlyCharges、TotalCharges。",['Python list'],['three named columns'],['column selection']),
(4,0,2,'计算当前数值列Q1。',['Series.quantile'],['q=0.25'],['quartiles']),
(4,0,2,'计算当前数值列Q3。',['Series.quantile'],['q=0.75'],['quartiles']),
(4,0,2,'计算IQR。',['arithmetic'],['IQR=Q3-Q1'],['Q1/Q3']),
(4,0,2,'计算异常值下限。',['arithmetic'],['lower=Q1-1.5*IQR'],['IQR']),
(4,0,2,'计算异常值上限。',['arithmetic'],['upper=Q3+1.5*IQR'],['IQR']),
(4,0,2,'保留当前值大于等于lower且小于等于upper的数据行。',['boolean filtering'],['inclusive lower and upper bounds'],['boolean masks']),
(5,1,3,'创建AvgCharges=TotalCharges/(tenure+1)。',['Series arithmetic','DataFrame column assignment'],['denominator tenure+1'],['numeric columns']),
(5,2,3,'定义9个指定service_cols字段。',['Python list','DataFrame column selection'],['nine official service columns'],['column names']),
(5,2,3,"按行apply统计9列中不等于字符串'No'的数量，axis=1，写入ServiceCount。",['DataFrame.apply','lambda','Series.sum'],["row != 'No'",'axis=1'],['boolean sum','row-wise apply']),
(5,3,3,"apply创建IsLongTerm：Contract不等于'Month-to-month'为1，否则为0。",['Series.apply','lambda','conditional expression'],["Contract != 'Month-to-month'"],['lambda']),
(6,1,4,'统计Churn各类数量并命名churn_counts。',['Series.value_counts'],["Churn categories No/Yes"],['categorical counts']),
(6,1,4,"使用bar绘制['No','Yes']及churn_counts对应高度。",['matplotlib.pyplot.bar'],["x=['No','Yes']",'height=churn_counts'],['Matplotlib figure']),
(6,1,4,"设置x轴标签为'Churn'。",['matplotlib.pyplot.xlabel'],["xlabel='Churn'"],['axis labels']),
(6,1,4,"设置y轴标签为'Count'。",['matplotlib.pyplot.ylabel'],["ylabel='Count'"],['axis labels']),
(6,2,4,'从df选择tenure、MonthlyCharges、TotalCharges并调用DataFrame.hist，figsize=(10,4)。',['DataFrame.hist'],['three named columns','figsize=(10,4)'],['histogram']),
(6,2,4,'调用matplotlib.pyplot.tight_layout自动调整子图间距。',['matplotlib.pyplot.tight_layout'],[],['subplots']),
(6,3,4,"Seaborn countplot：x=InternetService，hue=Churn，data=df。",['seaborn.countplot'],["x='InternetService'","hue='Churn'",'data=df'],['categorical plot']),
(6,4,4,"Seaborn boxplot：x=Churn，y=MonthlyCharges，data=df。",['seaborn.boxplot'],["x='Churn'","y='MonthlyCharges'",'data=df'],['box plot']),
(6,5,5,'pd.crosstab按Contract和Churn分组并按行归一化，得到每合同流失比例。',['pandas.crosstab'],["normalize='index'"],['contingency table']),
(6,5,5,'对交叉表绘制bar堆叠图，figsize=(6,4)。',['DataFrame.plot'],["kind='bar'",'stacked=True','figsize=(6,4)'],['crosstab']),
(6,6,5,"Seaborn kdeplot：x=tenure，hue=Churn，data=df，fill=True。",['seaborn.kdeplot'],["x='tenure'","hue='Churn'",'fill=True'],['kernel density']),
(6,7,5,"Seaborn boxplot：x=Churn，y=ServiceCount，data=df。",['seaborn.boxplot'],["x='Churn'","y='ServiceCount'",'data=df'],['feature ServiceCount']),
(7,0,5,"用map将Churn的No/Yes映射为0/1并赋回Churn列。",['Series.map'],["{'No':0,'Yes':1}"],['label encoding']),
(8,0,5,'用pandas.get_dummies对df独热编码并赋回df。',['pandas.get_dummies'],['apply to df'],['categorical encoding']),
(9,0,5,"分离X为df除Churn以外所有列。",['DataFrame.drop'],["columns=['Churn']"],['features vs label']),
(9,0,5,"分离y为df的Churn列。",['DataFrame column selection'],["y=df['Churn']"],['target label']),
(9,0,5,'创建StandardScaler对象。',['sklearn.preprocessing.StandardScaler'],[],['standardization']),
(9,0,5,'对X调用fit_transform，结果赋给X_scaled。',['StandardScaler.fit_transform'],['fit and transform X'],['scaling']),
(10,0,5,'将X_scaled以X.columns构造DataFrame并计算相关矩阵corr。',['pandas.DataFrame','DataFrame.corr'],['columns=X.columns'],['scaled matrix']),
(10,0,5,"用sns.heatmap画corr，cmap='coolwarm'、center=0。",['seaborn.heatmap'],["cmap='coolwarm'",'center=0'],['correlation']),
(11,0,6,"第一个子图画标准化前MonthlyCharges直方图，bins=30。",['matplotlib.pyplot.hist'],["column='MonthlyCharges'",'bins=30'],['histogram','subplots']),
(11,0,6,"第二个子图从X_scaled定位MonthlyCharges列后画hist，bins=30。",['scaled feature column lookup','matplotlib.pyplot.hist'],["feature='MonthlyCharges'",'bins=30'],['feature names','histogram']),
(12,0,6,'设置train_test_split测试集比例0.2。',['sklearn.model_selection.train_test_split'],['test_size=0.2'],['data split']),
(12,0,6,'设置train_test_split随机种子42。',['sklearn.model_selection.train_test_split'],['random_state=42'],['reproducibility']),
(12,0,6,'设置分层抽样以保持y类别比例。',['sklearn.model_selection.train_test_split'],['stratify=y'],['classification split']),
(13,0,6,'创建RandomForestClassifier对象。',['sklearn.ensemble.RandomForestClassifier'],['PDF未明确的参数需标inferred/not specified'],['classifier']),
(13,0,6,'使用训练集拟合随机森林。',['RandomForestClassifier.fit'],['training split'],['model fit']),
(13,0,6,'读取训练后feature_importances_。',['feature_importances_'],[],['feature importance']),
(13,0,6,'用np.argsort排序重要性并选前10个索引。',['numpy.argsort'],['top 10'],['ranking']),
(13,0,6,'用barh画前10个索引范围与重要性值。',['matplotlib.pyplot.barh'],['range(len(indices))','importances[indices]'],['horizontal bar']),
(13,0,6,'用yticks把前10个位置标为X.columns对应特征名。',['matplotlib.pyplot.yticks'],['X.columns[indices]'],['feature labels']),
]

def main():
    nb=json.loads(SRC.read_text(encoding='utf-8'))
    blanks=[]
    for ci,cell in enumerate(nb['cells']):
        if cell.get('cell_type')!='code':continue
        text=''.join(cell.get('source',[])) if isinstance(cell.get('source'),list) else cell.get('source','')
        for li,line in enumerate(text.splitlines(),1):
            for bi in range(line.count('____')):
                blanks.append({'cell_id':cell.get('id'),'cell_index':ci,'source_line':li,'blank_ordinal_in_line':bi+1,'line_context':line.strip()})
    assert len(blanks)==53,(len(blanks),'source notebook blank count differs from official PDF')
    assert len(TASKS)==53
    records=[]
    for blank,task in zip(blanks,TASKS):
        step,substep,page,requirement,apis,params,prereq=task
        stepblank=sum(1 for x in records if x['step']==step and x['substep']==substep)
        blank_id=f'<{stepblank+1}>'
        step_label=f'{step}.{substep}' if substep else str(step)
        step_key=f'{step:02d}'+(f'.{substep}' if substep else '')
        records.append({
            'point_id':f'STU-M1-S{step_key}-B{stepblank+1:02d}','official_group':'student','module':1,
            'step':step,'substep':substep,'official_step_label':step_label,'blank_id':blank_id,'pdf_page':page,'official_requirement':requirement,
            'api':apis,'required_parameters':params,'prerequisites':prereq,
            'web_question_ids':[],'notebook':'curriculum/releases/sample-student-m1-v1/模块一_电信客户流失分析_学生版.ipynb',
            'cell_id':blank['cell_id'],'cell_index':blank['cell_index'],'source_line':blank['source_line'],
            'classification':'必考','frequency':'未标高频（需跨PDF重复证据）','variant_coverage':False,
            'automatic_grading':False,'mapping_status':'exact official sample blank -> source cell; web-practice mapping pending',
            'source_line_context':blank['line_context']})
    out={'status':'PARTIAL: 53/53 official student Module1 blanks linked to the official sample Notebook source cells; practice web IDs, variants and grading not yet linked',
         'source_pdf':'references/学生组样题.pdf','module1_official_blank_count':53,'records':records}
    (ROOT/'reports/v06/student_module1_53_point_mapping.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('mapped direct sample blanks:',len(records))
if __name__=='__main__':main()
