#!/usr/bin/env python3
"""Create an unpublished, non-destructive Day05 wording revision in staging only.

Existing published releases and student files are never modified. No reference solutions are
embedded in this generator. This is a pilot, not a complete Module 1 rewrite.
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'curriculum/releases/day05-feature-engineering'
TARGET = ROOT / 'staging/v06/module1-clarity/day05-feature-engineering-v2'

REPLACEMENTS = {
 '03_函数名填空.ipynb': {
  '# <1> 对 total 列逐格套用函数（函数名填空）': '# <1> 先计算每笔金额 qty×unit_price。对每笔金额逐个分类：金额≥200为“大额”，否则为“小额”。只填函数名。',
  '# <2> 把渠道编码换成中文名字（函数名填空）': '# <2> 把渠道编码 M 映射为“门店”、W 映射为“网店”，只填映射方法名。',
  '# <3> 取 store 列中“-”前面的城市名（字符串方法名填空）': '# <3> store 如“南京-新街口”，取连字符前的城市名。先填字符串访问器名称。',
  '# <4> 判断 store 是否包含“网”字（字符串判断方法名填空）': '# <4> 判断每个 store 是否包含“网”，结果为 True 或 False；只填判断方法名。',
  '# <5> 去掉 store 列两端的空格（字符串方法名填空）': '# <5> 去掉每个 store 文字两端的空格，保留文字中间的空格；只填方法名。',
 },
 '04_参数填空.ipynb': {
  '# <1> 用 lambda 生成新列 size（填写 lambda 表达式）': '# <1> qty 是数量，unit_price 是单价，二者相乘得到每笔订单金额。\n# 请写一个 lambda：金额大于或等于 200 时返回“大额”，小于 200 时返回“小额”。\n# 把完整 lambda 表达式填入 apply 的括号；例如金额 200 应为“大额”，金额 199 应为“小额”。',
  '# <2> 填写 map 的字典参数': '# <2> 将渠道 M 映射为“门店”，W 映射为“网店”；在 map 括号中填写字典。',
  '# <3> 填写 split 的分隔符参数': '# <3> store 形如“南京-新街口”；填写分隔符，使 split 后第一项是城市。',
  '# <4> 用 apply 把数量大于 5 的标记为 True（填写 lambda 条件表达式）': '# <4> 对每笔 qty 判断是否严格大于 5；大于返回 True，否则返回 False。在 apply 中填完整 lambda。',
  '# <5> 统计各城市销售额（填写 groupby 与聚合参数）': '# <5> 按第3题得到的 city 列分组，统计每组 amount 的总和；只填写 groupby 的列名参数。',
  '# <6> 包含“网”字的记录数（填写 contains 参数）': '# <6> 统计 store 中包含“网”的订单行数；填写 contains 要查找的文字。',
 },
 '05_完整代码补全.ipynb': {
  "# <2> 用 lambda 造出 '大额'/'小额' 两档，结果为 df['size']": "# <2> 把 total 列每笔金额分为两档：金额≥200返回'大额'，否则返回'小额'；用 apply 和 lambda，结果存入 df['size']。",
 },
 '07_独立实训.ipynb': {
  '# 07 独立实训 · 电信客户特征工程': '# 07 引导式实训 · 电信客户特征工程（原文件名保留）',
  '# <2> 用 map 把 Contract 换成数字编码 0/1/2，结果列 ContractCode': '# <2> 用 map 转换合同：Month-to-month→0、One year→1、Two year→2，结果存入 ContractCode。',
  '# <4> 用 apply + 自定义函数给出服务等级 A/B/C（tenure>=36 为 A，>=12 为 B，其余 C）': '# <4> 给每位客户分级：tenure≥36为A；12≤tenure<36为B；tenure<12为C。补全函数的返回语句。',
  '# <6> 造出 tenure 分段文本特征（用 apply + lambda：<=12 短期, <=36 中期, 其余长期），结果列 term_text': '# <6> 为每个tenure分段：tenure≤12为短期；12<tenure≤36为中期；大于36为长期。结果列 term_text。',
 },
 '08_限时测试.ipynb': {
  '# 第1题：数量乘以单价得到金额，结果结果 total': '# 第1题：数量乘单价得到每笔订单金额，结果存入 total。',
  '# 第2题：把金额套上“大额/小额”标签，结果结果 size': '# 第2题：每笔金额≥200为“大额”，小于200为“小额”，结果存入 size。',
  '# 第3题：把 channel 编码换成中文名字，结果结果 name': '# 第3题：把 channel 中 M 映射为“门店”、W 映射为“网店”，结果存入 name。',
  '# 第4题：取出 store 里的城市名（“-”前面部分），结果结果 city': '# 第4题：取出 store 中连字符“-”前的城市名，结果存入 city。',
  '# 第5题：判断 store 是否含“网”字，结果结果 online': '# 第5题：判断 store 每行是否含“网”字，结果存入 online。',
 },

}


def source(cell):
    value = cell.get('source', '')
    return ''.join(value) if isinstance(value, list) else value


def build(source_dir=SOURCE, target_dir=TARGET):
    source_dir, target_dir = Path(source_dir), Path(target_dir)
    if target_dir.exists():
        raise FileExistsError(f'refusing to overwrite existing staging directory: {target_dir}')
    shutil.copytree(source_dir, target_dir, symlinks=False)
    try:
        for filename, replacements in REPLACEMENTS.items():
            path = target_dir / filename
            nb = json.loads(path.read_text(encoding='utf-8'))
            for old, new in replacements.items():
                matched = [c for c in nb['cells'] if old in source(c)]
                if len(matched) != 1:
                    raise ValueError(f'{filename}: expected exactly one match: {old}')
                cell = matched[0]
                cell['source'] = source(cell).replace(old, new)
            if filename == '04_参数填空.ipynb':
                intro = ('## 先理解 apply 和 lambda\n'
                         '一列数据可以想成一串数，`apply(函数)`会把其中每个值依次交给函数处理。'
                         '`lambda 参数: 表达式`用于写简短函数。\n\n'
                         '例如：对每个数字判断是否达到60，可写 `values.apply(lambda n: n >= 60)`；'
                         '如果 values 是 `[50, 60]`，得到 False、True。\n\n'
                         '本练习先判断题目要求和边界，再填写参数；执行后检查结果。每个代码单元依赖前面的变量，'
                         '请从上到下运行。')
                nb['cells'].insert(1, {'cell_type': 'markdown', 'id': 'clarify1',
                                       'metadata': {}, 'source': intro})
            path.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        lesson_path = target_dir / '01_知识点讲解.ipynb'
        lesson = json.loads(lesson_path.read_text(encoding='utf-8'))
        lesson['cells'].extend([
            {'cell_type': 'markdown', 'id': 'v06grp01', 'metadata': {}, 'source':
             '## 补充：分组汇总与计数\n生活中先把订单按城市分成几堆，再把每堆金额相加。'
             '`df.groupby(列名)[数值列].sum()`返回以分组名称为索引的Series；'
             '`series.value_counts()`返回每种值出现次数，默认不统计缺失值。\n\n'
             '先看下面的独立小表：甲市10+20=30，乙市5。修改城市或金额，再预测结果。'
             '若列名不存在会报KeyError；先用 `df.columns` 检查列名，注意大小写。'},
            {'cell_type': 'code', 'id': 'v06grp02', 'metadata': {}, 'execution_count': None, 'outputs': [],
             'source': "import pandas as pd\norders_demo = pd.DataFrame({'city': ['甲', '乙', '甲'], 'amount': [10, 5, 20]})\nprint(orders_demo.groupby('city')['amount'].sum())\nprint(orders_demo['city'].value_counts())"},
            {'cell_type': 'markdown', 'id': 'v06grp03', 'metadata': {}, 'source':
             '## 即时理解\n若再增加一笔乙市金额15的订单，乙市总金额是多少？'
             '先手算，再修改上方示例运行；不要直接修改正式数据文件。'},
            {'cell_type': 'code', 'id': 'v06grp04', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': ''},
        ])
        lesson_path.write_text(json.dumps(lesson, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        (target_dir / 'V06_修订说明.md').write_text(
            '# Day05题目表述修订草稿\n\n仅调整题意与前置说明，不改变原题答案、分值、数据及旧版文件。'
            '原课程和学生文件不受影响。本目录未发布、未配置自动评分。\n', encoding='utf-8')
    except Exception:
        shutil.rmtree(target_dir)
        raise
    return target_dir


if __name__ == '__main__':
    print('Staged:', build())
