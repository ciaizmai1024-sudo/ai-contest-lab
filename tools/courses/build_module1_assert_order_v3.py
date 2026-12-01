#!/usr/bin/env python3
"""Create additive Module1 inline V3 releases with plot assertions before plt.show()."""
from __future__ import annotations
import json, shutil, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'shared'))
from course_manifest import tree_checksum
MANIFEST=ROOT/'curriculum/manifest.json'; RELEASES=ROOT/'curriculum/releases'
PAIRS=[
 ('day06-matplotlib-v2-inline','day06-matplotlib-v3-inline','Day06 Matplotlib V3 inline（断言先于show）','官方样题专项训练V2/day06-matplotlib-v3-inline'),
 ('day09-module1-mock-v2-inline','day09-module1-mock-v3-inline','模块一综合模拟 V3 inline（断言先于show）','官方样题专项训练V2/day09-module1-mock-v3-inline'),
]

def read_cell(cell):
 s=cell.get('source',[])
 return ''.join(s) if isinstance(s,list) else s

def set_cell(cell,text):
 old=cell.get('source',[])
 cell['source']=text.splitlines(keepends=True) if isinstance(old,list) else text

def transform_day06(nb):
 changes=0
 for cell in nb['cells']:
  if cell.get('cell_type')!='code':continue
  s=read_cell(cell)
  pairs=[
   ('plt.show()\nassert len(plt.gca().patches) > 0','assert len(plt.gca().patches) > 0\nplt.show()'),
   ("plt.savefig('city.png')\nplt.show()\nassert os.path.exists('city.png')","plt.savefig('city.png')\nassert os.path.exists('city.png')\nplt.show()"),
   ("plt.savefig('hist.png')\nplt.show()\nassert os.path.exists('hist.png')","plt.savefig('hist.png')\nassert os.path.exists('hist.png')\nplt.show()"),
   ("plt.savefig('trend.png')\nplt.show()\nassert os.path.exists('trend.png')","plt.savefig('trend.png')\nassert os.path.exists('trend.png')\nplt.show()"),
   ("plt.title('数学成绩分布')\nplt.show()\n# 第2题：保存图片 chart1.png\n____\nassert os.path.exists('chart1.png')","plt.title('数学成绩分布')\n# 第2题：保存图片 chart1.png\n____\nassert os.path.exists('chart1.png')\nplt.show()"),
   ("plt.title('各班数学平均分')\nplt.show()\n____\nassert os.path.exists('chart2.png')","plt.title('各班数学平均分')\n____\nassert os.path.exists('chart2.png')\nplt.show()"),
  ]
  for old,new in pairs:
   if old in s:
    s=s.replace(old,new,1);changes+=1
  set_cell(cell,s)
 return nb, changes

def transform_day09(nb):
 changes=0
 for cell in nb['cells']:
  if cell.get('cell_type')!='code':continue
  s=read_cell(cell)
  if '# Step 6: same visual tasks' in s:
   start=s.index('# Step 6: same visual tasks')
   end=s.index('# Steps 7–8: labels and one-hot encoding')
   visual='''# Step 6: same visual tasks; collect figures, assert data/model invariants, then display.
counts=df['Churn'].value_counts().reindex(['No','Yes'],fill_value=0)
plt.bar(['No','Yes'],counts.values); plt.xlabel('Churn'); plt.ylabel('Count')
df[['tenure','MonthlyCharges','TotalCharges']].hist(figsize=(10,4)); plt.tight_layout()
plt.figure(); sns.countplot(x='InternetService',hue='Churn',data=df)
plt.figure(); sns.boxplot(x='Churn',y='MonthlyCharges',data=df)
rate=pd.crosstab(df['Contract'],df['Churn'],normalize='index'); rate.plot(kind='bar',stacked=True,figsize=(6,4))
plt.figure(); sns.kdeplot(x='tenure',hue='Churn',data=df,fill=True)
plt.figure(); sns.boxplot(x='Churn',y='ServiceCount',data=df)
'''
   s=s[:start]+visual+s[end:]
   tail="assert len(Xtr_s)==len(ytr) and len(Xte_s)==len(yte)"
   if tail not in s:raise ValueError('Day09 engineering assertions changed')
   s=s.replace(tail,tail+'\n# Run all plot-state-independent assertions before emitting any figures.\nplt.show()',1)
   replacements=[
    ("sns.heatmap(corr,cmap='coolwarm',center=0); plt.show()", "plt.figure(); sns.heatmap(corr,cmap='coolwarm',center=0)"),
    ("fig,axes=plt.subplots(1,2); axes[0].hist(Xtr['MonthlyCharges'],bins=30); axes[1].hist(Xtr_s_df['MonthlyCharges'],bins=30); plt.show()", "fig,axes=plt.subplots(1,2); axes[0].hist(Xtr['MonthlyCharges'],bins=30); axes[1].hist(Xtr_s_df['MonthlyCharges'],bins=30)"),
    ("plt.barh(range(len(indices)),importance[indices]); plt.yticks(range(len(indices)),X.columns[indices]); plt.show()", "plt.figure(); plt.barh(range(len(indices)),importance[indices]); plt.yticks(range(len(indices)),X.columns[indices])"),
   ]
   for old_plot,new_plot in replacements:
    if old_plot not in s:raise ValueError('Day09 remaining plot-show pattern changed')
    s=s.replace(old_plot,new_plot,1);changes+=1
  if '# <10> 画InternetService类别计数图' in s:
   old='plt.show()\n# <11> 生成Contract×Churn交叉表，按每行归一化，每行和应为1\nchurn_rate = ____\nassert (churn_rate.sum(axis=1).round(6) == 1).all()'
   new='# <11> 生成Contract×Churn交叉表，按每行归一化，每行和应为1\nchurn_rate = ____\nassert (churn_rate.sum(axis=1).round(6) == 1).all()\nplt.show()'
   if old not in s:raise ValueError('Day09 limit-test plot/assert sequence changed')
   s=s.replace(old,new,1);changes+=1
  set_cell(cell,s)
 return nb, changes

def build():
 data=json.loads(MANIFEST.read_text(encoding='utf-8'))
 entries=data['releases']; existing={e['release_id'] for e in entries}
 for old_id,new_id,title,dest in PAIRS:
  if new_id in existing:raise SystemExit(f'refusing to overwrite existing release {new_id}')
  src=RELEASES/old_id; dst=RELEASES/new_id
  shutil.copytree(src,dst)
  notebooks=[]; changes_total=0
  for p in sorted(dst.glob('*.ipynb')):
   nb=json.loads(p.read_text(encoding='utf-8'))
   nb,changes=transform_day06(nb) if old_id=='day06-matplotlib-v2-inline' else transform_day09(nb)
   changes_total+=changes
   ai=nb.setdefault('metadata',{}).setdefault('ai_contest',{})
   ai['release']=new_id; ai['version']='v075-assert-order'
   p.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
   notebooks.append(p.name)
  expected=6 if old_id=='day06-matplotlib-v2-inline' else 4
  if changes_total!=expected:raise ValueError(f'{old_id}: expected {expected} assertion-order edits, got {changes_total}')
  old=next(e for e in entries if e['release_id']==old_id)
  new={k:v for k,v in old.items() if k not in {'release_id','title','description','version','destination','notebooks','checksum','quality_gates','published','approval_note'}}
  new.update({'release_id':new_id,'title':title,'description':'V2 inline断言顺序修订版；图表状态断言/保存断言在plt.show()前执行。旧release与个人文件保留。',
    'version':'3-inline','destination':dest,'notebooks':notebooks,'groups':['student'],'published':False,
    'quality_gates':[{'result':'UNVERIFIED','reason':'assert-before-show static regression and affected notebook execution/answer checks pending; old release remains archived.'}],
    'approval_note':'Add-only assertion-order fix; preserve V2 release and all personal files.'})
  new['checksum']=tree_checksum(str(dst));entries.append(new)
 MANIFEST.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('created unpublished V3 releases:',[p[1] for p in PAIRS])

if __name__=='__main__':build()
