#!/usr/bin/env python3
"""Build the read-only Portal rating sidecar from the approved official tier matrix."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MATRIX=ROOT/'reports/v06/official_notebook_tier_matrix.json'
VERSION='v0.7.2'
OUT=ROOT/'curriculum/question_bank'/f'official_alignment_{VERSION}.json'
RELEASES={
 0:[],1:['day01-numpy-v1','day01-numpy-v1-v2-core'],2:['day02-pandas-v1'],3:['day03-data-cleaning'],4:['day04-boolean-iqr'],
 5:['day05-feature-engineering'],6:['day06-matplotlib'],7:['day07-seaborn'],8:['day08-sklearn'],9:['day09-module1-mock'],
 10:['day10-opencv-basics'],11:['day11-opencv-morphology'],12:['day12-opencv-contours-template'],13:['day13-opencv-card-digits'],
 14:['day14-pytorch-tensor'],15:['day15-pytorch-dataset'],16:['day16-pytorch-cnn'],17:['day17-pytorch-training'],18:['day18-pytorch-save-eval'],19:['day19-pytorch-predict']}

def build():
 matrix=json.loads(MATRIX.read_text(encoding='utf-8'))
 items={};day_offsets={}
 exact_ids={'pd-49'}
 for q in matrix['question_bank']:
  if q['question_id'] in exact_ids:category='必考'
  elif q.get('frequency_evidence'):category='高频'
  elif q.get('official_point_candidates'):category='变式强化'
  elif q['tier_candidate']=='必要基础':category='必要基础'
  elif q['tier_candidate']=='扩展':category='扩展'
  else:category='待审核'
  day=int(q.get('day',0));within_day=day_offsets.get(day,0);day_offsets[day]=within_day+1
  module_rank=0 if day<=9 else (1 if 10<=day<=13 else (2 if 14<=day<=19 else 3))
  training_order=module_rank*100000+day*1000+within_day
  items[q['question_id']]={
   'rating':category, 'group':'student','training_order':training_order,'course_day':day,'course_module_rank':module_rank,
   'official_point_ids':q.get('official_point_candidates',[]),
   'related_release_ids':RELEASES.get(q.get('day'),[]),
   'evidence':q.get('mapping_evidence',''),
   'frequency_evidence':q.get('frequency_evidence',[]),
   'mapping_status':'user-approved for v0.7.2 release; training-order sequence normalized to course order'
  }
 out={'version':1,'release':VERSION,'approval_status':'user-approved in conversation',
      'rating_labels':['必考','高频','必要基础','变式强化','扩展','待审核'],
      'default_group':'student','worker_question_ids':[],
      'worker_status':'worker-specific question mapping not yet present; keep student ratings separate',
      'counts':{'questions':len(items),'student':len(items),'worker':0},'questions':items}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 points=json.loads((ROOT/'reports/v06/student_module1_53_point_mapping.json').read_text(encoding='utf-8'))
 manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
 sample=next(r for r in manifest['releases'] if r['release_id']=='sample-student-m1-v1')
 for row in points['records']:row['student_destination']=sample['destination']
 points['version']=1;points['release']=VERSION;points['approval_status']='user-approved in conversation'
 (ROOT/'curriculum/question_bank'/f'official_points_{VERSION}.json').write_text(json.dumps(points,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('wrote sidecars',OUT,'questions',len(items),'module1 direct points',len(points['records']))
if __name__=='__main__':build()
