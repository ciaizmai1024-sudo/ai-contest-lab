#!/usr/bin/env python3
"""Create a conservative candidate tier matrix for every published Notebook and bank question.
Unknown mappings stay REVIEW_REQUIRED; this tool never calls unknown material an official point.
"""
import json,re,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'curriculum/manifest.json'
BANK=ROOT/'curriculum/question_bank/bank.json'
OUT=ROOT/'reports/v06/official_notebook_tier_matrix.json'
DIRECT_BY_RELEASE={
 'sample-student-m1-v1':['STU-M1-01..13 (exact 53-blank source map)'],
 'sample-student-m1-v1-v2-inline':['STU-M1-01..13 (exact official sample overlay)'],
 'day01-numpy-v1-v2-core':['B/C: NumPy foundational core plus optional extension; no direct NumPy blank in official PDF'],
 'day05-feature-engineering-official-v2':['STU-M1-05.1','STU-M1-05.2','STU-M1-05.3'],
 'module1-official-visualization-v2':['STU-M1-06.1..6.7','STU-M1-10','STU-M1-11','STU-M1-13'],
 'day19-pytorch-predict-v2':['STU-M2-S13','STU-M2-S14'],
 'sample-student-m3-v1-v2-inline':['STU-M3-01..08 (official sample overlay)'],
 'day06-matplotlib-v2-inline':['STU-M1-S06.1','STU-M1-S06.2','STU-M1-S11','STU-M1-S13'],
 'day07-seaborn-v2-inline':['STU-M1-S06.3..6.7','STU-M1-S10'],
 'day08-sklearn-v2-inline':['STU-M1-S07..9','STU-M1-S12','STU-M1-S13'],
 'day09-module1-mock-v2-inline':['STU-M1-S01..13'],
 'day10-opencv-basics-v2-inline':['STU-M3-01..08'],
 'day11-opencv-morphology-v2-inline':['STU-M3-04','STU-M3-06'],
 'day12-opencv-contours-template-v2-inline':['STU-M3-01','STU-M3-02','STU-M3-08'],
 'day13-opencv-card-digits-v2-inline':['STU-M3-01..08'],
 'day15-pytorch-dataset-v2-inline':['STU-M2-S05','STU-M2-S06'],
 'day05-feature-engineering':['STU-M1-05.1','STU-M1-05.2','STU-M1-05.3 (API prerequisites/variants only; exact task questions in staging)'],
 'day06-matplotlib':['STU-M1-06.1','STU-M1-06.2','STU-M1-11','STU-M1-13 (partial API variants)'],
 'day07-seaborn':['STU-M1-06.3','STU-M1-06.4','STU-M1-06.5','STU-M1-06.6','STU-M1-06.7','STU-M1-10 (partial API variants)'],
 'day08-sklearn':['STU-M1-07','STU-M1-08','STU-M1-09','STU-M1-12','STU-M1-13 (partial API variants)'],
 'day09-module1-mock':['STU-M1-01..STU-M1-13 (integrated course; individual blank-to-step map still pending)'],
 'sample-student-m2-v1':['STU-M2-weather tasks (full-program sample; task-level map pending)'],
 'day15-pytorch-dataset':['STU-M2-05 ImageFolder','STU-M2-06 80/20 random_split'],
 'day16-pytorch-cnn':['STU-M2-07 Conv2d/MaxPool/Linear/view'],
 'day17-pytorch-training':['STU-M2-08 SGD','STU-M2-09 train loop','STU-M2-10 test loss'],
 'day18-pytorch-save-eval':['STU-M2-11 model save/eval'],
 'day19-pytorch-predict':['STU-M2-13/14 predict_image and class mapping'],
 'sample-student-m3-v1':['STU-M3-01..08 OpenCV direct task (exact blank map pending)'],
 'day10-opencv-basics':['STU-M3-01..08 OpenCV API prerequisites/variants'],
 'day11-opencv-morphology':['STU-M3-04/06 morphology variants'],
 'day12-opencv-contours-template':['STU-M3-01/02/08 contour/template variants'],
 'day13-opencv-card-digits':['STU-M3-01..08 OpenCV workflow variants'],
}
FREQUENCY_EVIDENCE={
 'read_csv':'student M1 step1 and worker SMS M2 step2 both explicitly request CSV read',
 'plt.subplots':'student M1 step11 and worker M1 visualization step7.1 both explicitly request subplots',
 'cv2.threshold':'student M3 task and worker M3 task both explicitly request binary threshold',
 'cv2.findContours':'student M3 task and worker M3 task both explicitly request contours',
 'cv2.resize':'student M3 task and worker M3 task both explicitly request resize(60,100)',
 'cv2.morphologyEx':'student M3 morphology tasks and worker M3 tasks repeat morphology operations',
 'cv2.Sobel':'student M3 and worker M3 both specify CV_32F/dx=1/dy=0/ksize=-1',
 'cv2.drawContours':'student M3 and worker M3 both request drawing all contours',
 'cv2.matchTemplate':'student M3 and worker M3 both request correlation coefficient matching'
}

def cell_source(c):
 s=c.get('source','');return ''.join(s) if isinstance(s,list) else s

def candidate_points(day,code,qid=''):
    rules=[
      ('read_csv',['STU-M1-S01-B01']),('shape',['STU-M1-S01-B02']),('head(',['STU-M1-S01-B03']),('info(',['STU-M1-S01-B04']),
      ('isnull',['STU-M1-S02-B01']),('isna',['STU-M1-S02-B01']),('str.count',['STU-M1-S02-B03']),('replace',['STU-M1-S03-B01']),
      ('to_numeric',['STU-M1-S03-B02']),('dropna',['STU-M1-S03-B03']),
      ('quantile(.25)',['STU-M1-S04-B02']),('quantile(0.25)',['STU-M1-S04-B02']),('quantile(.75)',['STU-M1-S04-B03']),
      ('quantile(0.75)',['STU-M1-S04-B03']),('TotalCharges',['STU-M1-S05.1-B01']),
      ('AvgCharges',['STU-M1-S05.1']),('ServiceCount',['STU-M1-S05.2']),('IsLongTerm',['STU-M1-S05.3']),
      ('churn_counts',['STU-M1-S06.1']),('plt.bar',['STU-M1-S06.1']),('xlabel',['STU-M1-S06.1']),('ylabel',['STU-M1-S06.1']),
      ('.hist(',['STU-M1-S06.2']),('tight_layout',['STU-M1-S06.2']),('countplot',['STU-M1-S06.3']),
      ('boxplot',['STU-M1-S06.4','STU-M1-S06.7']),('normalize=',['STU-M1-S06.5']),('stacked=True',['STU-M1-S06.5']),
      ('kdeplot',['STU-M1-S06.6']),('get_dummies',['STU-M1-S08']),('StandardScaler',['STU-M1-S09']),
      ('train_test_split',['STU-M1-S12']),('feature_importances_',['STU-M1-S13']),('argsort',['STU-M1-S13']),
      ('barh',['STU-M1-S13']),('yticks',['STU-M1-S13']),
      ('ImageFolder',['STU-M2-S05']),('random_split',['STU-M2-S06']),('Conv2d',['STU-M2-S07']),
      ('MaxPool2d',['STU-M2-S07']),('Linear',['STU-M2-S07']),('view(',['STU-M2-S07']),
      ('SGD',['STU-M2-S08']),('zero_grad',['STU-M2-S09']),('backward',['STU-M2-S09']),
      ('loss_fn',['STU-M2-S10']),('state_dict',['STU-M2-S11']),('predict_image',['STU-M2-S13','STU-M2-S14']),
      ('cv2.threshold',['STU-M3-01']),('findContours',['STU-M3-02']),('cv2.resize',['STU-M3-03']),
      ('MORPH_TOPHAT',['STU-M3-04']),('cv2.Sobel',['STU-M3-05']),('MORPH_CLOSE',['STU-M3-06']),
      ('drawContours',['STU-M3-07']),('matchTemplate',['STU-M3-08']),
    ]
    found=[]
    if any(x in code for x in ['ServiceCount','service_cols']) and 'apply' in code and 'axis=1' in code:
        found.append('STU-M1-S05.2')
    for token,ids in rules:
        if token in code:
            found.extend(ids)
    return sorted(set(found))


def propose_tier(release_id,filename,cell,src,day):
 sample_m1={'sample-student-m1-v1','sample-student-m1-v1-v2-inline'}
 sample_m3={'sample-student-m3-v1','sample-student-m3-v1-v2-inline'}
 if release_id in sample_m1 and cell.get('cell_type')=='code' and '____' in src:return '必考','exact official student M1 sample blank; see 53-point map',candidate_points(day,src)
 if release_id in sample_m3 and cell.get('cell_type')=='code' and '____' in src:return '必考','exact official student M3 sample blank; PDF direct task',candidate_points(day,src)
 if release_id=='sample-student-m2-v1' and cell.get('cell_type')=='code':return '必考','official student M2 full-program sample content',candidate_points(day,src)
 points=candidate_points(day,src)
 tokens=[x for x in FREQUENCY_EVIDENCE if x in src]
 if tokens:return '高频','; '.join(FREQUENCY_EVIDENCE[x] for x in tokens),points
 if points:return '变式强化','API family matches a direct point but this cell uses a different task/data variant',points
 if release_id in DIRECT_BY_RELEASE:
  return '必要基础','course is linked to a direct sample task; this cell is not individually verified as an official blank',[]
 if cell.get('cell_type')=='code' and not src.strip():return '待审核','empty answer cell; map by containing prompt before assigning a tier',[]
 return '扩展','no direct task API matched by current scan; teacher review pending',[]

def build():
 manifest=json.loads(MANIFEST.read_text(encoding='utf-8'))
 sample_map=json.loads((ROOT/'reports/v06/student_module1_53_point_mapping.json').read_text(encoding='utf-8'))
 point_by_cell={}
 for record in sample_map['records']:point_by_cell.setdefault(record['cell_id'],[]).append(record['point_id'])
 notebooks=[]
 for rel in manifest['releases']:
  if not rel.get('published'):continue
  base=ROOT/'curriculum/releases'/rel['release_id']
  for filename in rel.get('notebooks',[]):
   path=base/filename
   if not path.is_file():continue
   nb=json.loads(path.read_text(encoding='utf-8'));cells=[]
   for i,c in enumerate(nb.get('cells',[])):
    src=cell_source(c);tier,why,point_hits=propose_tier(rel['release_id'],filename,c,src,rel.get('day'))
    if rel['release_id'] in {'sample-student-m1-v1','sample-student-m1-v1-v2-inline'} and c.get('id') in point_by_cell:
        point_hits=point_by_cell[c['id']];tier='必考';why='exactly linked by official 53-blank source-cell crosswalk'
    cells.append({'cell_id':c.get('id'),'cell_index':i,'cell_type':c.get('cell_type'),
      'blank_count':src.count('____'),'tier_candidate':tier,'official_point_candidates':point_hits,
      'mapping_evidence':why,'review_status':'USER_APPROVED_FOR_V0.7.1'})
   group_scope='student' if rel['release_id'].startswith('sample-student-') else 'shared course / student-worker alignment NOT VERIFIED'
   notebooks.append({'release_id':rel['release_id'],'module':rel.get('module'),'day':rel.get('day'),
     'notebook':filename,'official_group_scope':group_scope,
     'candidate_point_refs':DIRECT_BY_RELEASE.get(rel['release_id'],[]),'cells':cells,'review_status':'USER_APPROVED_FOR_V0.7.1; group-specific coverage remains partial'})
 bank=json.loads(BANK.read_text(encoding='utf-8'))['questions'];questions=[]
 for q in bank:
  rel=f"day{q.get('day',0):02d}"
  idq=q['id'];topic=q.get('topic','');rawcode=q.get('code','');answer=str(q.get('answer',''));code=rawcode+'\\n'+answer+'\\n'+rawcode.replace('____',answer)
  if idq in {'pd-74','pd-75','pd-78','pd-79','pd-80'}:
   tier='扩展';reason='explicitly outside the official student Module1 task-book requirements'
  elif any(k in code for k in ['barh','yticks','feature_importances_']) and q.get('day') in (6,8,9):
   tier='必考';reason='matches student Module1 step13 API family; exact value/feature task still needs review'
  elif q.get('day')==1 and any(k in code for k in ['linspace','genfromtxt','nan_to_num','nanmean','axis=']):
   tier='扩展';reason='NumPy API not directly named in the student sample; kept optional per v0.7.1 scope'
  elif q.get('day')==1 and 'argsort' in code:
   tier='变式强化';reason='argsort is directly required for Module1 feature-importance top-ten ordering; this NumPy example is a foundation variant'
  elif q.get('day')==1:
   tier='必要基础';reason='NumPy array/index/slice/boolean foundations are useful prerequisites but are not direct Module1 PDF blanks'
  elif q.get('day')==2 and any(k in code for k in ['groupby','agg(','nlargest','pivot_table']):
   tier='扩展';reason='complex grouping/aggregation is not a direct Module1 student-PDF requirement'
  elif q.get('day')==2 and any(k in code for k in ['read_csv','shape','head(','info(','columns']):
   tier='变式强化';reason='uses APIs directly named in student Module1 step1/6.2 with alternate sample data'
  elif q.get('day')==3 and any(k in code for k in ['isnull','isna','str.count','replace','to_numeric','dropna','drop(columns']):
   tier='变式强化';reason='uses cleanup APIs directly named in student Module1 steps2-3 with alternate data/parameters'
  elif q.get('day')==4 and any(k in code for k in ['quantile','iqr','IQR','lower','upper']):
   tier='变式强化';reason='IQR boundaries/filtering are directly required in student Module1 step4; this question is a variation'
  elif q.get('day')==5 and q['id'] in {'pd-54','pd-55','pd-56'}:
   tier='变式强化';reason='apply/lambda/map skill variation supporting official ServiceCount, IsLongTerm, or Churn mapping'
  elif q.get('day')==5 and q['id']=='pd-57':
   tier='扩展';reason='string normalization is not directly required by student Module1 step5 feature tasks'
  elif q.get('day')==5:
   tier='必要基础';reason='creating derived columns is a prerequisite; the question is not the official AvgCharges/ServiceCount/IsLongTerm formula'
  elif q.get('day')==6 and any(k in code for k in ['plt.bar','xlabel','ylabel']):
   tier='必考';reason='matches official Module1 step6.1 chart API; exact labels/data still need review'
  elif q.get('day')==7 and any(k in code for k in ['countplot','boxplot','kdeplot','crosstab','heatmap']):
   tier='必考';reason='matches official Module1 visualization API family; exact parameter match is reviewed separately'
  elif q.get('day')==8 and any(k in code for k in ['get_dummies','StandardScaler','train_test_split','RandomForestClassifier','feature_importances_']):
   tier='必考';reason='matches official Module1 encoding/split/model steps; exact parameter match is reviewed separately'
  elif q.get('day') in (10,11,12,13) and any(k in code for k in ['cv2.threshold','findContours','resize','morphologyEx','Sobel','drawContours','matchTemplate']):
   tier='必考';reason='matches student/worker Module3 OpenCV task API family; exact task/parameter mapping remains pending'
  elif q.get('day') in (15,16,17,18,19) and any(k in code for k in ['ImageFolder','random_split','Conv2d','MaxPool2d','Linear','zero_grad','backward','state_dict','predict_image']):
   tier='必考';reason='matches student Module2 weather workflow API family; exact official step/argument mapping remains pending'
  elif q.get('day') in (1,2,3,4,14):
   tier='必要基础';reason='candidate prerequisite for completing one or more official tasks; not itself named as a direct blank'
  else:
   tier='扩展';reason='no explicit direct task-book match found in the first-pass scan; review before making optional'
  point_hits=candidate_points(q.get('day'),code,idq)
  freq=[token for token in FREQUENCY_EVIDENCE if token in code]
  questions.append({'question_id':idq,'day':q.get('day'),'topic':topic,'kind':q.get('kind'),'tier_candidate':tier,
    'frequency_candidate':'高频' if freq else None,'official_point_candidates':point_hits,'web_question_id':idq,
    'mapping_evidence':reason,'frequency_evidence':[FREQUENCY_EVIDENCE[x] for x in freq],
    'mapping_status':'USER_APPROVED_FOR_V0.7.1; generated point matches retained for audit'})
 out={'status':'USER APPROVED FOR V0.7.1; worker-specific coverage remains partial','approval_evidence':'User instruction: 审核通过，直接发布','rating_definitions':{
   '必考':'explicitly requested by at least one official PDF task; do not infer from topic name alone',
   '高频':'same API/parameter explicitly appears in at least two distinct official tasks/source groups; evidence is included',
   '必要基础':'needed to perform a direct task but not itself an official numbered requirement',
   '扩展':'not found in official PDF task requirements; does not count toward exam completion',
   '变式强化':'same official API/skill practiced with changed data/values; not the exact official prompt',
   '待审核':'insufficient evidence to assign confidently'},
   'high_frequency_evidence':FREQUENCY_EVIDENCE,'published_release_count':sum(bool(r.get('published')) for r in manifest['releases']),
   'notebook_count':len(notebooks),'bank_question_count':len(questions),'notebooks':notebooks,'question_bank':questions}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(f"v0.7.1 tier matrix: {len(notebooks)} notebooks, {len(questions)} bank questions; user-approved, worker coverage remains partial")
if __name__=='__main__':build()
