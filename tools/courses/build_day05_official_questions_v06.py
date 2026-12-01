#!/usr/bin/env python3
"""Create a staging-only, 40-item Day05 question set grounded in official student PDF step 5."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'staging/v06/official-sample-alignment'

ITEMS=[
('A','AvgCharges formula','给定DataFrame列TotalCharges与tenure，完整写出AvgCharges赋值，分母必须是tenure+1。'),
('B','AvgCharges boundary','输入TotalCharges=1200、tenure=11，计算AvgCharges并打印；解释+1对分母的影响。'),
('B','AvgCharges tenure zero','输入TotalCharges=75、tenure=0，按官方公式计算；结果应为75且不发生除零。'),
('C','AvgCharges zero charges','输入TotalCharges=0、tenure=8，创建新列并确认结果为0。'),
('B','AvgCharges many rows','对三行(100,0)、(240,2)、(700,6)生成AvgCharges，输出顺序必须和输入一致。'),
('C','AvgCharges vectorized expression','给定两列，使用Series算术一次生成整列；禁止逐行for循环，检查shape未变。'),
('C','AvgCharges assignment','生成AvgCharges后验证原TotalCharges列没有被改写。'),
('B','AvgCharges numeric type','输入三条数值记录，生成AvgCharges后检查该列为数值类型而非字符串。'),
('C','AvgCharges expected values','对(360,5)、(1000,9)按官方公式计算，打印两项并保留原始精度。'),
('B','AvgCharges distinguish formula','比较TotalCharges/tenure与TotalCharges/(tenure+1)，选择PDF要求的公式，并用tenure=4展示差异。'),
('C','AvgCharges index alignment','输入索引为[10,20]的Series，新增AvgCharges并证明行索引与原DataFrame对齐。'),
('C','AvgCharges missing precondition','说明在正式流程中TotalCharges/tenure应先完成缺失清洗；构造缺失样本并输出缺失位置，不把NaN伪装成0。'),
('A','ServiceCount exact columns','按PDF原样建立service_cols，必须包含9列：PhoneService、MultipleLines、InternetService、OnlineSecurity、OnlineBackup、DeviceProtection、TechSupport、StreamingTV、StreamingMovies。'),
('A','ServiceCount apply axis','用df[service_cols].apply(lambda row: (row != \'No\').sum(), axis=1)生成ServiceCount；不得把axis写成0。'),
('B','ServiceCount one row','一行服务值为Yes,No,DSL,No,Yes,No,Yes,No,No；按“字符串不等于No”规则计算数量。'),
('B','ServiceCount literal No internet service','一行包含InternetService=No internet service，其余8项为No。严格按PDF的!=\'No\'条件计数，并解释为何字符串精确相等影响结果。'),
('B','ServiceCount literal No phone service','一行包含MultipleLines=No phone service，其余服务列为No。严格执行官方比较规则并打印ServiceCount。'),
('C','ServiceCount all No','九个服务列全为No，计算ServiceCount并验证等于0。'),
('C','ServiceCount all non-No','九个服务列均为非No字符串，计算ServiceCount并验证等于9。'),
('B','ServiceCount axis diagnosis','构造2行×3服务列的小表；分别解释axis=1和axis=0的输出形状，最终创建逐客户计数列。'),
('C','ServiceCount preserve row order','对3名客户生成ServiceCount，验证输出长度、索引顺序与原DataFrame一致。'),
('B','ServiceCount exclude label','给DataFrame额外加Churn列；确认service_cols不包含Churn，结果仅统计服务字段。'),
('C','ServiceCount no accidental numeric sum','服务字段为字符串时使用布尔比较!=\'No\'再sum；不要把服务文字转数值相加。'),
('B','ServiceCount column list validation','若service_cols漏掉StreamingMovies，ServiceCount会少统计该服务；写代码检查列名集合并说明缺列时的异常。'),
('C','ServiceCount selected columns only','DataFrame另含customerID和MonthlyCharges；演示只对service_cols行级apply，不把其他列计入服务数。'),
('B','ServiceCount two customers','客户甲服务值[Yes,No,Yes]、客户乙[No,No,No]，用三个演示服务列逐行统计并输出[2,0]。'),
('C','ServiceCount exact string condition','给一行值[No,No internet service,No phone service]，分别用!=\'No\'得到的布尔值，并按官方文字规则汇总。'),
('A','IsLongTerm apply lambda','用Contract.apply和lambda生成IsLongTerm：Contract不等于Month-to-month记1，否则记0。'),
('B','IsLongTerm month-to-month','给合同Month-to-month，计算IsLongTerm并验证0。'),
('B','IsLongTerm one year','给合同One year，计算IsLongTerm并验证1。'),
('B','IsLongTerm two year','给合同Two year，计算IsLongTerm并验证1。'),
('C','IsLongTerm several rows','合同序列[Month-to-month, One year, Two year]，用apply逐值生成[0,1,1]。'),
('B','IsLongTerm literal comparison','合同字符串有前后空格时，先检查原值；不得偷偷改官方比较规则，说明清洗空格属于前置数据清洗。'),
('C','IsLongTerm other category','合同值为非Month-to-month的其它有效类别时，按官方“不等于月付即1”规则处理。'),
('B','IsLongTerm integer output','生成列后检查取值只属于0/1且类型适合后续建模。'),
('C','IsLongTerm preserve source','生成IsLongTerm时保留原Contract文本列，并打印两列对应关系。'),
('B','IsLongTerm not map','本题要求apply；用Series.apply(lambda...)写出规则，并说明它对Series每个值调用一次。'),
('C','IsLongTerm count','对4条合同[Month-to-month,One year,Month-to-month,Two year]生成标签，并统计长期合同数量。'),
('C','feature trio integration','用含两行客户、TotalCharges/tenure/9服务列/Contract的DataFrame，从空白代码单元创建AvgCharges、ServiceCount、IsLongTerm三列并核对shape。'),
('B','apply output alignment','对Series调用apply后，展示输入索引和结果索引；说明为什么需要保留每个客户对应的特征行。'),
]

def build():
    assert len(ITEMS)==40 and len({x[1] for x in ITEMS})==40
    rid='day05-feature-engineering-official-v2';release=STAGE/'curriculum/releases'/rid
    if release.exists():raise FileExistsError(release)
    release.mkdir(parents=True)
    cells=[{'cell_type':'markdown','id':'official-day05-intro','metadata':{},'source':'# Day05｜官方模块一特征工程考点专项（40题草稿）\n\n依据学生组样题PDF第3页步骤5.1–5.3。A=官方原要求；B=完成原要求的必要基础；C=同类变式。题目用于人工训练，当前无答案键/自动评分，所有映射和评分状态NOT RUN。官方服务计数按字面`!= \'No\'`执行；“No internet service”等值因此会被计数，实际业务语义需教师另行说明，不擅自改官方规则。每题从空白代码单元独立作答。'}]
    records=[]
    for i,(level,topic,prompt) in enumerate(ITEMS,1):
        qid=f'd05-of-{i:02d}'
        text=f'## {qid}｜{topic}\n\n**分类：{level}**；官方锚点：学生组PDF第3页步骤5.1–5.3。\n\n{prompt}\n\n请从空白开始编写最短可读程序；打印/断言能证明结果。'
        cells.append({'cell_type':'markdown','id':hashlib.sha256(qid.encode()).hexdigest()[:8],'metadata':{},'source':text})
        cells.append({'cell_type':'code','id':hashlib.sha256((qid+'code').encode()).hexdigest()[:8],'metadata':{},'execution_count':None,'outputs':[],'source':''})
        records.append({'question_id':qid,'official_group':'student','module':1,'step':'5.1–5.3','pdf_page':3,'classification':level,'topic':topic,'prompt':prompt,'web_question_id':None,'answer_key_status':'NOT RUN / withheld pending repository privacy decision','notebook':'01_官方考点专项.ipynb','markdown_cell_id':cells[-2]['id'],'code_cell_id':cells[-1]['id'],'variant_coverage':False,'automatic_grading':False})
    nb={'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'ai_contest':{'release':rid,'group':'student','module':1,'day':5,'assessment':'ungraded-draft'}},'nbformat':4,'nbformat_minor':5}
    (release/'01_官方考点专项.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    (release/'README.md').write_text('# Day05 Official Feature Engineering practice\n\n40 curated prompts: 4 A direct requirement tasks, necessary foundations and variants. No answer key or grader included; teacher review and answer equivalence checks NOT RUN.\n',encoding='utf-8')
    stage_manifest=STAGE/'curriculum/manifest.json';m=json.loads(stage_manifest.read_text(encoding='utf-8'))
    old=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
    base=next(e for e in old['releases'] if e['release_id']=='day05-feature-engineering')
    entry={k:v for k,v in base.items() if k not in {'release_id','version','title','description','destination','notebooks','checksum','published','quality_gates'}}
    entry.update(release_id=rid,version='2',title='Day05官方特征工程考点专项V2',description='40项A/B/C分层无骨架练习草稿；依据学生组PDF第3页步骤5.1–5.3。',destination='官方样题专项训练V2/学生组/Day05',notebooks=['01_官方考点专项.ipynb'],datasets=[],checksum=None,published=False,quality_gates=[{'result':'NOT RUN','reason':'no reference answers, teacher review, or web grader yet'}])
    sys.path.insert(0,str(ROOT/'shared'));import course_manifest
    entry['checksum']=course_manifest.tree_checksum(str(release));m['releases'].append(entry)
    stage_manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    out=STAGE/'day05_official_question_registry.json';out.write_text(json.dumps({'status':'draft; no grading','official_source':'references/学生组样题.pdf p.3 steps 5.1-5.3','questions':records},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return rid,len(records)
if __name__=='__main__':print('STAGED NOT PUBLISHED',build())
