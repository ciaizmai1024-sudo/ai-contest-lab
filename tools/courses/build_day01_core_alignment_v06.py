#!/usr/bin/env python3
"""Create a versioned Day01 core/optional split from the unpublished module1 draft."""
import hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'staging/v06/module1-autonomy-v2/curriculum/releases/day01-numpy-v1-v2'
STAGE=ROOT/'staging/v06/official-sample-alignment'
RID='day01-numpy-v1-v2-core'

def src(cell):
 s=cell.get('source','');return ''.join(s) if isinstance(s,list) else s

def build():
 target=STAGE/'curriculum/releases'/RID
 if target.exists():raise FileExistsError(target)
 shutil.copytree(SOURCE,target)
 p=target/'01_知识点讲解.ipynb';nb=json.loads(p.read_text(encoding='utf-8'))
 # Core lesson: preserve array creation, shape, indexing/slicing, boolean filtering, argsort.
 keep_ids={'d856512c','9f844fb9','aba6ffcc','e286fedc','f18e499e','626317a1','233bc2a5','064165bd','2c550cac','9f721c72','0bf90a3f','b773a733','095c4ce7','513a888e','v06rev01','v06rev02'}
 core=[];optional=[]
 for c in nb['cells']:
  if c.get('id') in keep_ids:core.append(c)
  elif c.get('id') in {'0bbd436a','7434a791','v06csv01','v06csv02','v06csv03','v06nan01','v06nan02','v06nan03','v06nan04'}:optional.append(c)
 # Remove linspace from required creation example and explain that it is extension.
 for c in core:
  s=src(c)
  if c.get('id')=='d856512c':
   c['source']="# Day01 NumPy核心｜数组、索引切片、布尔筛选、argsort\n> 核心训练优先用于官方样题数据/特征操作的数组基础。CSV专用读取与高级缺失值处理放在13选学拓展，不占核心必修训练时间。\n\n**核心目标**：创建数组、读取shape、索引/切片、布尔条件筛选、用argsort返回排序下标。"
  elif c.get('id')=='e286fedc':
   c['source']="## 2. 数组创建（核心）\n`np.zeros`、`np.ones`和`np.arange`创建数组；`arange`不包含终点；等距采样函数放在选学拓展。"
  elif c.get('id')=='f18e499e':
   c['source']="print(np.zeros(3))\nprint(np.ones((2, 2)))\nprint(np.arange(0, 10, 2))  # 0,2,4,6,8，不含10"
  elif c.get('id')=='095c4ce7':
   c['source']="## 核心小结\n- 创建数组并用shape检查行列。\n- 下标从0开始；切片左闭右开，负步长可反向。\n- 布尔条件筛选先判断，再用数组索引取True位置。\n- argsort返回原数组下标，常用于排序/取前几名。\n- CSV专用读取、等距采样与高级缺失值处理属于13选学拓展。"
  if c.get('id') in keep_ids:pass
 # Replace the original lesson cells with only the chosen core sequence.
 nb['cells']=core
 nb['metadata'].setdefault('ai_contest',{}).update(release=RID,version='v06-preview',focus='official-core')
 p.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 # Remove optional APIs from the core fill-in set while retaining array/index/slice/boolean/argsort practice.
 fill=target/'03_代码填空.ipynb';fnb=json.loads(fill.read_text(encoding='utf-8'))
 fnb['cells'][1]['source']="""import numpy as np
# <1> 用列表创建一维数组arr
arr = np.____
# <2> 查看arr的shape
print(____)
# <3> 创建3行4列全0数组z
z = np.____
# <4> 创建二维数组m=[[1,2],[3,4],[5,6]]
m = ____
print(z.shape,m.shape)"""
 fnb['cells'][2]['source']="""# <5> 用布尔索引选出arr中大于4的元素
big = arr[____]
print(big)
# <6> 取m第2行所有列（行下标从0开始）
row = ____
print(row)
# <7> 用argsort返回arr从小到大排序的下标
order = np.____
print(order)"""
 fill.write_text(json.dumps(fnb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 # Keep the error-fix and timed-test questions on core indexing/slicing/Boolean/argsort, not NaN/axis APIs.
 bug=target/'05_错误修复.ipynb';bnb=json.loads(bug.read_text(encoding='utf-8'))
 bnb['cells'][6]['source']="""import numpy as np
m=np.array([[1,2,3],[4,5,6]])
value=m[2,1]  # 目标：第二行第二列，提示：下标从0开始
assert value==5
print('错误3已修复')"""
 bnb['cells'][8]['source']="""import numpy as np
a=np.array([2,4,6,8])
part=a[1:4]  # 目标：[4,6]；提示：stop不包含在结果中
assert list(part)==[4,6]
print('错误4已修复')"""
 bug.write_text(json.dumps(bnb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 timed=target/'07_限时测试.ipynb';tnb=json.loads(timed.read_text(encoding='utf-8'))
 tnb['cells'][3]['source']="""# 第4题：反向切片，得到u从后向前的元素
u=np.array([4,9,1]); reverse=u[____]
assert list(reverse)==[1,9,4]"""
 tnb['cells'][4]['source']="""# 第5题：用布尔条件选出大于10的元素
w=np.array([5,12,30,8,11]); selected=w[____]
assert list(selected)==[12,30,11]"""
 timed.write_text(json.dumps(tnb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 # Optional lesson contains removed CSV/NaN/linspace material and the old CSV-based independent exercise.
 old_ind=json.loads((target/'06_独立实训.ipynb').read_text(encoding='utf-8'))
 ext_cells=[{'cell_type':'markdown','id':'day01-optional-intro','metadata':{},'source':'# Day01 NumPy选学拓展（非样题必修）\n\n以下CSV读取、linspace、axis聚合、NaN均值与nan_to_num用于拓展/数据工程；官方学生组样题没有要求以NumPy genfromtxt完成这些步骤。完成核心训练后按需选做。'},
 {'cell_type':'markdown','id':'day01-optional-linspace-md','metadata':{},'source':'## 选学：np.linspace\n用于生成闭区间内指定个数的等距点；官方样题未直接要求。'},
 {'cell_type':'code','id':'day01-optional-linspace-code','metadata':{},'execution_count':None,'outputs':[],'source':'import numpy as np\nprint(np.linspace(0,1,5))'}]
 ext_cells.extend(optional)
 ext_cells.append({'cell_type':'markdown','id':'day01-optional-csv-task','metadata':{},'source':'## 选学实训：从CSV到缺失值排名\n以下旧CSV任务保留为可选练习，不计必修完成率。'})
 for c in old_ind['cells']:
  c= dict(c); c['metadata']=dict(c.get('metadata',{})); ext_cells.append(c)
 ext={'cells':ext_cells,'metadata':nb['metadata'],'nbformat':4,'nbformat_minor':5}
 (target/'13_选学拓展.ipynb').write_text(json.dumps(ext,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 (target/'06_独立实训.ipynb').unlink()
 # Official independent task uses arrays, not a CSV-only API.
 ip=target/'09_独立编程.ipynb';ind=json.loads(ip.read_text(encoding='utf-8'))
 md=ind['cells'][0]
 md['source']="""# 09 独立编程｜NumPy成绩数组分析（核心）

**无代码骨架任务**：从空白开始，使用给定的三列成绩数据完成数组分析；只考数组、shape、索引切片、布尔筛选与排序位置。

数据行（语文、数学、英语）：[78,90,85]、[92,75,88]、[84,95,80]、[68,82,91]。

要求：创建二维数组并报告shape；用索引/切片取第2行和数学列；用布尔条件找出数学≥80的行；用argsort生成数学成绩从高到低的行下标（从0计）；打印每个结果并解释argsort给的是下标不是排好序的值。

此题对标数组、索引切片、布尔筛选、argsort。"""
 md['id']='day01-core-independent-prompt'
 ip.write_text(json.dumps(ind,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 (target/'README.md').write_text('''# Day01 V2核心/拓展分层草稿

核心必修讲解和独立任务聚焦数组、索引/切片、布尔筛选与argsort。原CSV/genfromtxt、linspace、axis/NaN变换实训改名为`13_选学拓展.ipynb`，不纳入样题必修时间。旧Day01 release与学生副本保持不变；此release仍未评分。
''',encoding='utf-8')
 # Add a release entry to the existing unpublished official-alignment manifest.
 oldm=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
 base=next(x for x in oldm['releases'] if x['release_id']=='day01-numpy-v1')
 entry={k:v for k,v in base.items() if k not in {'release_id','version','title','description','destination','notebooks','checksum','published','quality_gates'}}
 entry.update(release_id=RID,version='2.1',title='Day01 NumPy核心与选学拓展V2',description='核心训练聚焦数组/索引/切片/布尔条件/argsort；非样题直接要求的CSV/linspace/NaN工程技巧单列选学。',destination='官方样题专项训练V2/学生组/Day01_NumPy核心',notebooks=sorted(x.name for x in target.glob('*.ipynb')),datasets=base.get('datasets',[]),checksum=None,published=False,quality_gates=[{'result':'NOT RUN','reason':'new core/extension split draft; full answer/teacher gate pending'}])
 sys.path.insert(0,str(ROOT/'shared'));import course_manifest
 entry['checksum']=course_manifest.tree_checksum(str(target))
 mp=STAGE/'curriculum/manifest.json';m=json.loads(mp.read_text(encoding='utf-8'));m['releases'].append(entry)
 mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 return entry

if __name__=='__main__':
 e=build();print('STAGED NOT PUBLISHED',e['release_id'],e['notebooks'])
