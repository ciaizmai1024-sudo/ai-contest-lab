#!/usr/bin/env python3
"""Staging-only direct visual-task practice from student sample PDF pages 4–6."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'staging/v06/official-sample-alignment'
ITEMS=[
('S6.1-1',"官方步骤6.1：从df统计Churn各类别数量，按['No','Yes']顺序排列；空类别按0处理。"),
('S6.1-2','官方步骤6.1：用plt.bar按No/Yes顺序绘制类别计数，x标签顺序和高度必须一一对应。'),
('S6.1-3','官方步骤6.1：给当前柱状图设置x轴标签为Churn。'),
('S6.1-4','官方步骤6.1：给当前柱状图设置y轴标签为Count。'),
('S6.2-1','官方步骤6.2：从df选择tenure、MonthlyCharges、TotalCharges三列，调用DataFrame.hist并设置figsize=(10,4)。'),
('S6.2-2','官方步骤6.2：调用plt.tight_layout避免3个直方图子图挤压或重叠。'),
('S6.3-1','官方步骤6.3：用Seaborn countplot绘制InternetService类别计数，按Churn分组着色，数据df。'),
('S6.4-1','官方步骤6.4：用Seaborn boxplot绘制Churn分组下MonthlyCharges分布，显式指定data=df。'),
('S6.5-1',"官方步骤6.5：用pd.crosstab统计Contract×Churn，并以normalize='index'计算每种合同内部比例。"),
('S6.5-2',"官方步骤6.5：交叉表用kind='bar'、stacked=True绘制堆叠条图，figsize=(6,4)。"),
('S6.6-1','官方步骤6.6：sns.kdeplot使用x=tenure、hue=Churn、data=df并设置fill=True；检查两个类别图例。'),
('S6.7-1','官方步骤6.7：sns.boxplot使用x=Churn、y=ServiceCount、data=df显示服务数分布。'),
('S10-1','官方步骤10：将标准化X_scaled恢复为带X.columns的DataFrame，求相关矩阵corr。'),
('S10-2',"官方步骤10：sns.heatmap使用corr、cmap='coolwarm'、center=0；标题说明相关系数含义。"),
('S11-1','官方步骤11：第一个子图画未标准化MonthlyCharges直方图，bins=30。'),
('S11-2','官方步骤11：第二个子图从X_scaled中定位MonthlyCharges列并画直方图，bins=30。'),
('S13-1','官方步骤13：按np.argsort特征重要性取前10个索引，并用barh画出水平条形图。'),
('S13-2','官方步骤13：用yticks将前10条位置映射为X.columns对应特征名，顺序与barh一致。'),
]

def build():
    rid='module1-official-visualization-v2';folder=STAGE/'curriculum/releases'/rid
    if folder.exists():raise FileExistsError(folder)
    folder.mkdir(parents=True)
    cells=[{'cell_type':'markdown','id':'official-visual-intro','metadata':{},'source':'# 学生组官方图表考点专项（18题草稿）\n\n直接依据学生组样题PDF第4–6页步骤6、10、11、13。每题为独立空白代码单元；题意中的列名/参数按PDF保留。当前无参考答案、grader或网页题目ID；教师审核/正确等价答案验证NOT RUN。'}]
    registry=[]
    for n,(point,prompt) in enumerate(ITEMS,1):
        qid=f'viz-of-{n:02d}'; md=f'## {qid}｜官方考点 {point}\n\n**分类：A 官方直接考点**；来源：学生组PDF页4–6。\n\n{prompt}\n\n从空白开始编写并运行；不得把题目参数默默替换为近似值。'
        mid=hashlib.sha256((rid+qid+'md').encode()).hexdigest()[:8];cid=hashlib.sha256((rid+qid+'code').encode()).hexdigest()[:8]
        cells.extend([{'cell_type':'markdown','id':mid,'metadata':{},'source':md},{'cell_type':'code','id':cid,'metadata':{},'execution_count':None,'outputs':[],'source':''}])
        registry.append({'question_id':qid,'official_group':'student','module':1,'official_blank':point,'pdf_pages':[4,5,6],'classification':'A','requirement':prompt,'web_question_id':None,'notebook':'01_官方图表考点专项.ipynb','markdown_cell_id':mid,'code_cell_id':cid,'variant_training':False,'auto_grading':False,'review':'NOT RUN'})
    nb={'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'ai_contest':{'release':rid,'group':'student','module':1,'assessment':'ungraded-draft'}},'nbformat':4,'nbformat_minor':5}
    (folder/'01_官方图表考点专项.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    (folder/'README.md').write_text('官方直接考点空白练习；无答案键/无自动评分，staging only。\n',encoding='utf-8')
    oldm=json.loads((ROOT/'curriculum/manifest.json').read_text());base=next(x for x in oldm['releases'] if x['release_id']=='day06-matplotlib')
    entry={k:v for k,v in base.items() if k not in {'release_id','version','title','description','destination','notebooks','datasets','checksum','published','quality_gates'}}
    entry.update(release_id=rid,version='2',title='学生组官方Matplotlib/Seaborn任务V2',description='18个官方图表直接考点空白训练草稿。',destination='官方样题专项训练V2/学生组/Day06-Day07',notebooks=['01_官方图表考点专项.ipynb'],datasets=[],checksum=None,published=False,quality_gates=[{'result':'NOT RUN','reason':'answer key/web grader/teacher review pending'}])
    sys.path.insert(0,str(ROOT/'shared'));import course_manifest
    entry['checksum']=course_manifest.tree_checksum(str(folder))
    mp=STAGE/'curriculum/manifest.json';m=json.loads(mp.read_text());m['releases'].append(entry);mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
    rp=STAGE/'day06_07_official_question_registry.json';rp.write_text(json.dumps({'status':'draft; not integrated with web bank','source':'references/学生组样题.pdf pages 4-6','questions':registry},ensure_ascii=False,indent=2)+'\n')
    return rid,len(registry)
if __name__=='__main__':print('STAGED NOT PUBLISHED',build())
