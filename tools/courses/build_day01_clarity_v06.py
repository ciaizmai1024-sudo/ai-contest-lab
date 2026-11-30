#!/usr/bin/env python3
"""Build a separate Day01 teaching supplement; never change published files or student work."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'curriculum/releases/day01-numpy-v1'
TARGET = ROOT / 'staging/v06/module1-clarity/day01-numpy-v2'

SUPPLEMENT = [
 ('md', 'v06csv01', '''## 补充一：读带表头的CSV
为什么需要它？比赛成绩常保存在文本表格，而不是直接写成数组。`np.genfromtxt(fname, delimiter=None, skip_header=0)`可以读数值表：`fname`是路径或文件对象；`delimiter`默认None，按空白分隔；`skip_header`默认0，跳过指定行数。返回NumPy数组，只有数值的二维表通常得到二维浮点数组。示例使用内存文本，不改任何文件。'''),
 ('code', 'v06csv02', '''import io
import numpy as np
csv_text = '语文,数学\\n70,80\\n90,\\n'
sample = np.genfromtxt(io.StringIO(csv_text), delimiter=',', skip_header=1)
print(sample)
print('形状:', sample.shape, '类型:', sample.dtype)'''),
 ('md', 'v06csv03', '''逐行看：`StringIO`把文字当文件读取；逗号分隔每列；跳过第一行表头；空字段在本例中成为NaN。尝试删除`skip_header=1`，再观察结果，之后恢复设置。真实文件应从当前Notebook目录寻找`data/day01_scores.csv`；找不到时先检查路径和当前工作目录。即时思考：如果用分号分隔，哪个参数需要改变？'''),
 ('md', 'v06nan01', '''## 补充二：缺失值与列平均
`np.isnan(a)`返回与输入相同形状的布尔数组；`np.nanmean(a, axis=None)`默认把全部元素一起求平均，`axis=0`按列求平均。返回数值或数组；全NaN的切片会给出NaN并可能产生警告。不能把缺失值当作0直接平均。'''),
 ('code', 'v06nan02', '''measurements = np.array([[3.0, np.nan], [7.0, 9.0]])
print('缺失位置:', np.isnan(measurements))
print('每列平均:', np.nanmean(measurements, axis=0))
print('结果形状:', np.nanmean(measurements, axis=0).shape)'''),
 ('md', 'v06nan03', '''## 补充三：排序前处理缺失值
`np.nan_to_num(x, nan=0.0)`默认把NaN替换为0，可用`nan=`指定替换值。注意：默认还会处理正负无穷；此处只讨论NaN。它返回处理后的数组，默认不修改原数组。对于已知非负的成绩，用`nan=-1`可让缺失在倒序排名中排在有效成绩之后；若数据可能小于-1，则这个约定不可靠，应单独处理缺失掩码。'''),
 ('code', 'v06nan04', '''scores_demo = np.array([12.0, np.nan, 25.0])
valid_for_sort = np.nan_to_num(scores_demo, nan=-1)
print('排序用数据:', valid_for_sort)
print('倒序位置:', np.argsort(valid_for_sort)[::-1])
print('原始数据仍含缺失:', np.isnan(scores_demo).sum())'''),
 ('md', 'v06rev01', '''## 补充四：反向切片
`sequence[start:stop:step]`的step默认为1；`[::-1]`省略起止并把步长设为-1，从最后一个元素向前取。步长不能为0，否则产生`ValueError`。切片得到新视图还是新副本取决于对象类型；不要假定NumPy切片修改不会影响原数组。

即时理解：`[2, 4, 6][::-1]`得到什么？先预测再运行；它与把数字取负有什么区别？'''),
 ('code', 'v06rev02', '''example = np.array([2, 4, 6])
print(example[::-1])
print('原数组:', example)'''),
]


def build(source=SOURCE, target=TARGET):
    source, target = Path(source), Path(target)
    if target.exists():
        raise FileExistsError(f'refusing to overwrite existing staging directory: {target}')
    shutil.copytree(source, target)
    try:
        path = target / '01_知识点讲解.ipynb'
        nb = json.loads(path.read_text(encoding='utf-8'))
        for kind, cell_id, body in SUPPLEMENT:
            cell = {'cell_type': 'markdown' if kind == 'md' else 'code',
                    'id': cell_id, 'metadata': {}, 'source': body}
            if kind == 'code':
                cell.update(execution_count=None, outputs=[])
            nb['cells'].append(cell)
        path.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        (target/'V06_修订说明.md').write_text(
            '# Day01补充讲解（未发布）\n\n在旧讲解后增加CSV、缺失值、排序和负步长示例；旧题、数据和学生文件不变。未接入评分。\n',
            encoding='utf-8')
    except Exception:
        shutil.rmtree(target)
        raise
    return target


if __name__ == '__main__':
    print('Staged:', build())
