#!/usr/bin/env python3
"""Build the v0.7.1 read-only Portal Notebook/cell rating sidecar from the approved matrix."""
import json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MATRIX=ROOT/'reports/v06/official_notebook_tier_matrix.json'
VERSION='v0.7.2'
OUT=ROOT/'curriculum/question_bank'/f'notebook_alignment_{VERSION}.json'
PRIORITY={'必考':0,'高频':1,'必要基础':2,'变式强化':3,'扩展':4,'待审核':5}

def build():
 matrix=json.loads(MATRIX.read_text(encoding='utf-8'));rows={}
 for n in matrix['notebooks']:
  cells=[]
  for c in n['cells']:
   cells.append({'cell_id':c.get('cell_id'),'cell_index':c.get('cell_index'),'cell_type':c.get('cell_type'),
      'rating':c.get('tier_candidate','待审核'),'official_point_ids':c.get('official_point_candidates',[]),
      'blank_count':c.get('blank_count',0),'evidence':c.get('mapping_evidence','')})
  count=Counter(c['rating'] for c in cells)
  priority=sorted(count,key=lambda x:(PRIORITY.get(x,9),x))
  primary=priority[0] if priority else '待审核'
  points=sorted({p for c in cells for p in c['official_point_ids']})
  rows[f"{n['release_id']}/{n['notebook']}"]={'release_id':n['release_id'],'notebook':n['notebook'],
      'group_scope':n['official_group_scope'],'primary_rating':primary,'rating_counts':dict(count),
      'official_point_ids':points,'cells':cells,'approval_status':'USER_APPROVED_FOR_V0.7.2'}
 out={'version':1,'release':VERSION,'approval_status':'user-approved in conversation',
      'rating_definitions':matrix['rating_definitions'],'notebook_count':len(rows),'notebooks':rows}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('wrote notebook sidecar',len(rows),'notebooks',sum(len(r['cells']) for r in rows.values()),'cells')
if __name__=='__main__':build()
