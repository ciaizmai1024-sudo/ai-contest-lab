#!/usr/bin/env python3
"""Build additive V0.6 Day00 Python foundations in a non-production staging tree.

This intentionally writes under staging/v06, NOT curriculum/releases or the host-mounted
production curriculum. It never edits the current manifest or any student's existing Notebook.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
RELEASE_ID='day00-python-foundations-v3'

STAGE_A=[
('md',"""# Day00-A｜变量、类型、字符串与容器

**建议时间：45–60分钟。** 本阶段可单独学习；不要求先修Python。先尝试预测输出，再运行代码。

**今天会做什么**：给数据命名、区分整数/小数/文字、转换类型、使用`print`，并选择字符串/列表/元组/字典存放数据。

**C语言对照**：C通常先声明类型，例如`int score = 80; printf("%d\\n", score);`；Python通常写`score = 80`，变量类型随绑定的值确定，输出用`print(score)`。Python不用每行写分号，也不用大括号包住代码块。

> 只讲后续数据分析和竞赛Notebook会用到的基础，不要求先学完整Python语言规范。"""),
('md',"""## 1. 变量与基本类型：给数据贴标签

生活中把“85”写在学生成绩卡上，标签是`score`。Python变量保存对象，不需提前声明类型。

- `int`：整数；`float`：小数；`str`：文字；`bool`：`True/False`。
- `type(value)`返回类型对象；`type(value).__name__`返回类型名称字符串；`print(*objects, sep=' ', end='\\n')`把对象显示出来并返回`None`。`sep`默认空格，`end`默认换行。
- `f'姓名:{name}'`把变量值插入字符串；`str(x)`也可转成文字。
- C里的`int score`与Python里的`score = 85`对照：Python不用先写类型；同名变量可重新绑定，但初学阶段尽量让含义清晰。

下面逐行看：先绑定整数，再绑定小数与字符串；`type(...).__name__`显示类型名称。"""),
('code',"""score = 85                 # 变量名score绑定一个整数
ratio = 0.85               # 小数是float
student_name = '小林'       # 引号里的内容是str
passed = score >= 60       # 比较结果是bool
print(score, ratio, student_name, passed)
print(type(score).__name__, type(ratio).__name__, type(student_name).__name__)

# 即时理解：第二次赋值后，score的值和类型分别是什么？
score = '85'
print(score, type(score).__name__)"""),
('md',"""**观察与常见错误**：最后一行把整数换成了字符串。两个值打印都像85，但`'85' + 1`会触发`TypeError`，因为文字不能直接和整数相加。不要只看屏幕外观，先查`type(x)`。"""),
('code',"""# 安全演示：捕获错误并显示异常类型，不让Notebook中断
try:
    print('85' + 1)
except TypeError as err:
    print(type(err).__name__, err)

# 修复思路：明确把文字转换为整数
print(int('85') + 1)"""),
('md',"""## 2. 字符串与类型转换

字符串`str`用引号包住；`int(x)`转整数，`float(x)`转小数，`str(x)`转文字。转换函数返回新值，不会自动改写原变量。

- `int('85')`返回整数85；`float('3.5')`返回浮点数3.5；`str(80)`返回文字`'80'`。
- `int('3.5')`会抛`ValueError`，因为`'3.5'`不是整数格式；要用`int(float('3.5'))`会舍掉小数部分，只有题目确实要求整数时才这样做。
- `print('分数:', score)`允许一次输出多个对象，默认以空格分隔；`print(..., sep=' | ')`可修改分隔符。
- 竞赛CSV读入的数字有时是字符串，必须先看类型再做数值计算。"""),
('code',"""text_score = '85'
score = int(text_score)          # 返回int，不改变text_score
price_text = '3.5'
price = float(price_text)        # 返回float
label = str(score)               # 返回str
print(score, price, label, sep=' | ')
print(f'成绩标签：{label}')
print('原值仍是文字:', type(text_score).__name__)

# 预测：这里应使用int还是float？运行后检查类型。
value = float('3.5')
print(value, type(value).__name__)"""),
('md',"""## 3. 列表、元组、字典：按用途选容器

**生活比喻**：列表像可改动的购物清单；元组像打印后固定的屏幕尺寸；字典像用姓名查成绩的通讯录。

| 类型 | 例子 | 用途/返回类型 | 易错点 |
|---|---|---|---|
| 列表`list` | `[80, 92, 75]` | 有顺序、可修改的一组值 | 下标从0开始；越界触发`IndexError` |
| 元组`tuple` | `(200, 3)` | 有顺序、通常表示固定尺寸 | 元素不能原位修改；不能写`size[0] = 100` |
| 字典`dict` | `{'小林': 85}` | 用唯一键查对应值 | 键不存在会触发`KeyError` |

方括号`items[i]`按位置取列表/元组；`mapping[key]`按键查字典；`len(container)`返回元素数`int`。C里常见数组长度/结构体访问语法不同，Python容器会记录长度，字典可用文字键。"""),
('code',"""scores = [80, 92, 75]
screen_size = (200, 3)
score_by_name = {'小林': 85, '小周': 91}
print(scores[0], screen_size[0], score_by_name['小周'])
print('人数:', len(scores))

scores[1] = 95                    # list可修改
print(scores)
# 尝试修改元组会TypeError：screen_size[0] = 100
# 尝试查询不存在的名字会KeyError：score_by_name['小吴']"""),
('md',"""**常见错误与修复**：索引是从0开始，不是从1开始；先用`len(x)`查看长度。字典查询前可用`if name in score_by_name`检查键是否存在。元组用来表达固定配置，不要把它当成可修改列表。"""),
('code',"""name = '小吴'
if name in score_by_name:
    print(score_by_name[name])
else:
    print(name, '尚无成绩')

# C/Python读法对照
# C数组常写 score[0]；Python列表也从score[0]开始，但可直接append新增元素。
scores.append(88)                # append(item)在末尾添加一个值，返回None
print(scores, '新人数=', len(scores))"""),
('md',"""## 4. 独立小任务（不提供程序骨架）

自行完成以下任务：
1. 建立变量`name`、`scores`（至少3个整数）、`fixed_size`（宽和高）和`mapping`（姓名到成绩）。
2. 打印姓名、人数、第二个成绩、固定尺寸宽度和字典中一个姓名的成绩。
3. 把一个数字字符串转换为整数并加10；再把结果转换成字符串打印。

先在下一空白代码单元从第一行开始写程序。没有隐藏参考答案，也不自动计分；可按上方要求逐项自查。"""),
('code',''),
('md',"""## 即时自测（先口算再运行）

```python
x = '12'
print(type(x).__name__)
print(int(x) + 3)
```

先写下预测，再在空白单元运行自己的副本。如果答案不同，先检查引号和转换位置。"""),
('code',''),
]

STAGE_B=[
('md',"""# Day00-B｜条件、循环、索引切片与函数

**建议时间：50–70分钟。** 可单独学习，但先完成A会更轻松。C语言基础可以帮助理解条件和循环；本阶段对照缩进、冒号、`range`和Python函数。

**目标**：用`if`判断、`for/range`重复处理、索引/切片取数据、定义并调用函数；理解简短`lambda`和列表推导式。"""),
('md',"""## 1. if：让程序按条件选择

生活中“分数达到60就及格，否则不及格”就是条件分支。Python写`if condition:`，下一行必须缩进；多个条件用`elif`，兜底用`else`。

- 条件表达式返回`bool`。
- 比较符：`==`相等、`!=`不等、`>`、`>=`、`<`、`<=`；`and/or/not`组合条件。
- C语言常用`if (score >= 60) { ... }`；Python用冒号和缩进界定代码块，不写大括号。
- `=`是赋值，`==`才是比较。缩进错会得到`IndentationError`。"""),
('code',"""score = 76
if score >= 90:
    level = '优秀'
elif score >= 60:
    level = '及格'
else:
    level = '需要补习'
print(level)

# 改成59、60、90，观察边界值走哪个分支。"""),
('md',"""## 2. for与range：按次数重复

`for item in items:`依次取容器中的元素。需要数次数时用`range(start, stop, step)`：起点包含、终点不包含，默认`start=0`、`step=1`。只有`range(stop)`时从0数到`stop-1`。

它返回可迭代的`range`对象，不会直接返回列表。C语言`for (i=0; i<n; i++)`在Python中常写`for i in range(n):`。`range(0)`不运行循环体；步长为0会触发`ValueError`。"""),
('code',"""scores = [72, 88, 95]
for score in scores:
    print('成绩=', score)

for i in range(1, 4):          # 1、2、3，不含4
    print('第', i, '次')

# 手算输出的总次数，再运行核对。")"""),
('md',"""## 3. 索引与切片：按位置取数据

索引从0开始，`items[-1]`取最后一项。切片`items[start:stop:step]`左闭右开；省略start/stop表示从头/到尾，省略step表示1。`items[::-1]`是step=-1的反向遍历。

切片返回新序列（如list切片返回list）；原序列不因切片而改变。`step=0`无效；索引越界会`IndexError`，普通切片超出范围通常会自动截断。

C语言数组通常需要显式循环实现区间复制；Python切片能直接表达。竞赛中常用于取前几行、取列或按成绩反向排名。"""),
('code',"""names = ['小林', '小周', '小吴', '小郑']
print(names[0], names[-1])
print(names[1:3])       # 下标1、2，不含3
print(names[:2])        # 前两个
print(names[::-1])      # 反向
print(names)            # 原列表未改变

# 修改step为2，再观察选中位置。"""),
('md',"""## 4. def：把重复步骤装进函数

`def function_name(parameter):`定义函数；函数调用时参数接收输入；`return`把结果交还调用者。没有显式`return`时函数返回`None`。

默认参数写在`参数=默认值`位置，例如`def add_tax(price, rate=0.1)`；调用时可省略`rate`。函数参数名、局部变量和外部同名变量要区分。C函数也有参数/返回类型声明；Python通常不强制写类型，但仍要按约定传入合适值。

逐行看：函数先接收一批分数，计算总和，再返回平均数。`sum`返回数值；除法`/`结果通常是float。"""),
('code',"""def average(values):
    total = sum(values)       # 对可迭代数值求和
    count = len(values)       # 元素数
    return total / count      # 把平均数返回给调用处

scores = [70, 80, 90]
result = average(scores)
print(result, type(result).__name__)

# 边界测试：空列表会除以0。真实使用时应先检查输入。"""),
('md',"""**真实错误与修复**：`average([])`会触发`ZeroDivisionError`。不要用宽泛的`except:`掩盖错误；先判断是否为空，或定义清楚空数据的业务结果。"""),
('code',"""def safe_average(values):
    if len(values) == 0:
        return None              # 本例约定：无数据时返回None
    return sum(values) / len(values)

print(safe_average([]))
print(safe_average([70, 80]))"""),
('md',"""## 5. lambda与列表推导式：简短批量处理

`lambda x: expression`创建函数对象，调用后返回表达式的计算结果；它只能写一个表达式，适合短小转换，不适合多步流程。列表推导式`[expression for item in items]`生成新的list。

例如`scores.apply(lambda x: x+1)`常见于Pandas课程，但在学会`def`、参数和返回值前不应直接照抄。列表推导会返回list；输入为空时返回空列表。"""),
('code',"""add_one = lambda x: x + 1
values = [10, 20, 30]
new_values = [add_one(x) for x in values]
print(new_values)
# 同一逻辑的普通函数写法更容易调试。
def add_one_named(x):
    return x + 1
print([add_one_named(x) for x in values])"""),
('md',"""## 独立编程任务（无代码框架）

任务：给定一组学生成绩，自行写函数`count_pass(scores, threshold=60)`，返回及格人数；空列表返回0。调用函数处理两组不同成绩，并打印结果。先自己设计循环/条件，不要复制上方平均分函数。

下一单元完全空白，请从函数定义开始。无自动分数；教师可根据程序、边界值及解释人工核对。"""),
('code',''),
('md',"""## 即时理解检查

不运行先预测：`range(2, 7, 2)`依次给出哪些值？`names[1:3]`为什么不包含下标3？写下答案后，在新代码单元验证。"""),
('code',''),
]

STAGE_C=[
('md',"""# Day00-C｜导入、路径、CSV、异常与类

**建议时间：60–80分钟。** 可独立学习；做竞赛数据任务前建议先完成A和B。课程只介绍后续会用到的模块/文件/类基础，不要求掌握高级面向对象设计。

**目标**：导入模块，定位个人工作目录中的CSV，处理常见数据异常，理解类、对象、`self`、`__init__`、继承和`super()`。"""),
('md',"""## 1. import：使用标准库

模块像工具箱。`import csv`导入CSV工具，`import pathlib`导入路径工具，`from pathlib import Path`只取出Path类。`import numpy as np`是给模块起短名，后续课程会采用。

导入本身返回模块对象并绑定变量名；不要用`csv.py`或`pathlib.py`给自己的文件命名，否则可能遮住标准库模块。"""),
('code',"""import csv
from pathlib import Path

print('当前工作目录:', Path.cwd())
print('csv模块对象:', csv)
print('Path类型:', type(Path('.')).__name__)"""),
('md',"""## 2. Path与CSV文件

相对路径从当前工作目录开始；`Path.cwd()`无参数，返回当前目录的Path对象；`Path('data') / 'scores.csv'`用平台安全方式拼路径。`Path.exists()`返回bool；`mkdir(parents=True, exist_ok=True)`创建目录，`parents`默认False，`exist_ok`默认False；这里开启后可重复运行。

`Path.read_text(encoding='utf-8')`读取全部文字并返回str，路径不存在时抛`FileNotFoundError`。文件写入时要小心覆盖：`Path.open('x', encoding='utf-8', newline='')`只在目标不存在时新建；若已存在会抛`FileExistsError`，适合保护学生已有文件。读取用`mode='r'`；`with`结束后文件自动关闭。

CSV（逗号分隔文本）用`csv.DictReader(file, delimiter=',')`逐行读成dict；`fieldnames=None`默认用首行作为列名，每个字段初始为str。`csv.writer(file, delimiter=',')`返回writer，`writer.writerow(row)`写入一行，默认逗号分隔。文件用`newline=''`是csv模块推荐方式；UTF-8用于本项目中文。

随课程下发的`data/day00_demo_scores.csv`是只读示例输入，Notebook只读取不重写。另一个写入例子使用独立文件名和`mode='x'`；重复运行会提示文件已存在并保留内容。"""),
('code',"""import csv
from pathlib import Path

data_dir = Path('data')
csv_path = data_dir / 'day00_demo_scores.csv'
assert csv_path.exists(), '请从课程目录运行，确认data/day00_demo_scores.csv已下发'

with csv_path.open('r', encoding='utf-8', newline='') as file:
    for row in csv.DictReader(file, delimiter=','):
        print(row, type(row['score']).__name__)  # CSV字段读入后是str"""),
('code',"""output_path = data_dir / 'day00_student_output.csv'
try:
    # mode='x' 只创建新文件；若同名文件已存在，绝不会覆盖。
    with output_path.open('x', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, delimiter=',')
        writer.writerow(['name', 'score'])
        writer.writerow(['小林', 85])
    print('创建新示例:', output_path.name)
except FileExistsError:
    print('输出文件已存在，保留原内容:', output_path.name)"""),
('md',"""**参数与返回值**：`DictReader(f, fieldnames=None, restkey=None, restval=None, dialect='excel', ... )`；本例省略`fieldnames`，所以首行作为字段名；传入`delimiter=','`表示逗号分隔。迭代产生dict。`Path.open`返回文本文件对象。`writer.writerow(row)`写一行，返回写入字符数。

**典型错误**：路径不存在会`FileNotFoundError`；忘记编码可能乱码；把字符串成绩直接和整数相加会`TypeError`。先检查当前目录，再按实际问题修复。"""),
('code',"""from pathlib import Path

missing = Path('data/no_such_file.csv')
try:
    missing.read_text(encoding='utf-8')
except FileNotFoundError as err:
    print(type(err).__name__, '请检查文件名和当前目录')

# 修复：检查随课程下发的输入文件，并用Path读取纯文本。
print(csv_path.exists(), csv_path.name, csv_path.read_text(encoding='utf-8').splitlines()[0])"""),
('md',"""## 3. 异常处理：只处理预计会发生的错误

`try`包住可能失败的语句；`except ValueError`只处理数值转换失败；`finally`无论是否异常都会执行，常用于清理（文件用`with`更省心）。异常对象提供错误信息，但不应吞掉所有错误。

CSV字段`'八十'`不能转整数，会触发`ValueError`。可以记录这行无效并继续；如果业务要求所有行都正确，也可直接让错误暴露给教师排查。异常不是“程序坏掉”，而是需要明确处理的输入情况。"""),
('code',"""raw_score = '八十'
try:
    score = int(raw_score)
except ValueError as err:
    print(type(err).__name__, err)
    score = None
finally:
    print('转换尝试结束')
print('转换结果:', score)

# 修改raw_score='80'再运行，观察成功路径。"""),
('md',"""## 4. 类、对象、self与__init__

类是创建对象的说明书；对象是按说明书创建的一份实际数据。`class Student:`定义类；`__init__(self, name, score)`在创建对象时初始化数据；`self`指当前这个对象，调用`student.describe()`时Python会自动把student作为self传入。

- 方法返回什么由`return`决定；下例`describe()`返回str。
- 构造参数`name/score`是本例必填，没有默认值；不给会触发`TypeError`。`__init__`负责初始化且通常隐式返回`None`。
- C可以用`struct Student`存字段；Python类还可把数据和相关方法放在一起。初学者先会读懂和简单创建对象即可，不要求复杂类设计。"""),
('code',"""class Student:
    def __init__(self, name, score):
        self.name = name        # 保存到当前对象
        self.score = score

    def describe(self):
        return f'{self.name}：{self.score}分'

student = Student('小林', 85)   # 自动调用__init__
print(student.describe())       # 调用方法，返回str
print(type(student).__name__)"""),
('md',"""## 5. 继承与super()

子类可以复用父类行为，再增加自己的内容。`class WeatherStudent(Student):`表示继承；`super().__init__(...)`调用父类初始化，避免复制同一段字段设置。继承只在“确实是一种”关系时使用，不是每个程序都要写类。

逐行读：子类新增`project`字段；`describe`先取父类返回文字，再补充项目名。"""),
('code',"""class WeatherStudent(Student):
    def __init__(self, name, score, project):
        super().__init__(name, score)
        self.project = project

    def describe(self):
        base_text = super().describe()
        return base_text + '；项目：' + self.project

learner = WeatherStudent('小周', 92, '天气分类')
print(learner.describe())"""),
('md',"""## 跨知识点小任务（不提供代码骨架）

从头写一个小程序：
1. 用`Path`在`data/`创建你自己的CSV，至少包含姓名和成绩两列（3条数据，其中一条故意放入非数字成绩）。
2. 用`csv.DictReader`读取；用`try/except ValueError`处理坏成绩并打印有效成绩。
3. 自己定义一个`Student`类，使用`self`和`__init__`保存姓名、成绩，写方法返回描述；再派生一个子类，用`super()`复用初始化并添加项目名。
4. 对不存在的文件给出友好提示，不要使用宽泛`except:`。

下一格是空白单元，不含函数框架。请独立完成，保存后再对照任务清单自查；当前没有自动评卷规则，不能把“运行无异常”误称为评分通过。"""),
('code',''),
('md',"""## 即时自测

先回答再运行：`DictReader`每个字段初始是什么类型？`Student('小林', 80).describe()`中`self`是谁？缺文件时最具体的异常类型是什么？在新单元用自己的小例子验证。"""),
('code',''),
]


# Pilot ability-level registry. IDs describe teachable skills, not inherited topic tags.
KNOWLEDGE_POINTS=[
 {'id':'python.variable.assignment','phase':'A','anchor':'## 1. 变量与基本类型','title':'变量绑定与赋值','prerequisites':[],'material_pages':['python_ai_competition_practice_student_123p.pdf:p4-18']},
 {'id':'python.type.int_float_str_bool','phase':'A','anchor':'## 1. 变量与基本类型','title':'区分基础数据类型','prerequisites':['python.variable.assignment'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p4-18']},
 {'id':'python.string.f_string','phase':'A','anchor':'## 2. 字符串与类型转换','title':'字符串与f-string','prerequisites':['python.type.int_float_str_bool'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p4-18']},
 {'id':'python.type.convert','phase':'A','anchor':'## 2. 字符串与类型转换','title':'int/float/str类型转换','prerequisites':['python.type.int_float_str_bool'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p4-18']},
 {'id':'python.print.sep_end','phase':'A','anchor':'## 1. 变量与基本类型','title':'print参数sep/end','prerequisites':['python.variable.assignment'],'material_pages':['ai_competition_quickstart_60p.pdf:p3-5']},
 {'id':'python.list.mutation_index','phase':'A','anchor':'## 3. 列表、元组、字典','title':'列表索引与修改','prerequisites':['python.type.int_float_str_bool'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p4-18']},
 {'id':'python.tuple.immutable','phase':'A','anchor':'## 3. 列表、元组、字典','title':'元组固定配置与不可变性','prerequisites':['python.type.int_float_str_bool'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p4-18']},
 {'id':'python.dict.key_lookup','phase':'A','anchor':'## 3. 列表、元组、字典','title':'字典键值查找','prerequisites':['python.string.f_string'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p4-18']},
 {'id':'python.branch.if_elif_else','phase':'B','anchor':'## 1. if','title':'条件分支','prerequisites':['python.type.int_float_str_bool'],'material_pages':['ai_competition_quickstart_60p.pdf:p3-5']},
 {'id':'python.loop.for_iterable','phase':'B','anchor':'## 2. for与range','title':'for遍历序列','prerequisites':['python.list.mutation_index'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p12-14']},
 {'id':'python.loop.range_bounds','phase':'B','anchor':'## 2. for与range','title':'range起止与步长','prerequisites':['python.loop.for_iterable'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p12-14']},
 {'id':'python.sequence.index_zero','phase':'B','anchor':'## 3. 索引与切片','title':'零起始索引','prerequisites':['python.list.mutation_index'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p6']},
 {'id':'python.slice.bounds_step','phase':'B','anchor':'## 3. 索引与切片','title':'切片左闭右开与步长','prerequisites':['python.sequence.index_zero'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p6']},
 {'id':'python.slice.negative_step','phase':'B','anchor':'## 3. 索引与切片','title':'负步长反向遍历','prerequisites':['python.slice.bounds_step'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p6','ai_competition_quickstart_60p.pdf:p9']},
 {'id':'python.function.def_return','phase':'B','anchor':'## 4. def','title':'函数参数与return','prerequisites':['python.variable.assignment'],'material_pages':['ai_competition_quickstart_60p.pdf:p5']},
 {'id':'python.function.default_argument','phase':'B','anchor':'## 4. def','title':'默认参数','prerequisites':['python.function.def_return'],'material_pages':[]},
 {'id':'python.lambda.expression','phase':'B','anchor':'## 5. lambda','title':'单表达式lambda','prerequisites':['python.function.def_return'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p8-9']},
 {'id':'python.list.comprehension','phase':'B','anchor':'## 5. lambda','title':'列表推导式','prerequisites':['python.loop.for_iterable'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p8-9']},
 {'id':'python.module.import_alias','phase':'C','anchor':'## 1. import','title':'模块导入与别名','prerequisites':['python.variable.assignment'],'material_pages':[]},
 {'id':'python.path.cwd_relative','phase':'C','anchor':'## 2. Path与CSV文件','title':'工作目录与相对路径','prerequisites':['python.module.import_alias'],'material_pages':['ai_competition_quickstart_60p.pdf:p10-11','python_ai_competition_practice_student_123p.pdf:p20-23']},
 {'id':'python.path.exists_mkdir','phase':'C','anchor':'## 2. Path与CSV文件','title':'Path检查与创建目录','prerequisites':['python.path.cwd_relative'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p20-23']},
 {'id':'python.path.open_mode','phase':'C','anchor':'## 2. Path与CSV文件','title':'Path读写/独占创建模式','prerequisites':['python.path.cwd_relative'],'material_pages':['python_ai_competition_practice_student_123p.pdf:p20-23']},
 {'id':'python.csv.writerow','phase':'C','anchor':'## 2. Path与CSV文件','title':'CSV逐行写入与不覆盖','prerequisites':['python.path.open_mode','python.csv.DictReader'],'material_pages':['ai_competition_quickstart_60p.pdf:p10-11']},
 {'id':'python.csv.DictReader','phase':'C','anchor':'## 2. Path与CSV文件','title':'CSV字段读取','prerequisites':['python.path.open_mode','python.dict.key_lookup'],'material_pages':['ai_competition_quickstart_60p.pdf:p10-11','python_ai_competition_practice_student_123p.pdf:p20-23']},
 {'id':'python.csv.text_conversion','phase':'C','anchor':'## 3. 异常处理','title':'CSV字符串转数值','prerequisites':['python.csv.DictReader','python.type.convert'],'material_pages':['python_ai_competition_quickstart_60p.pdf:p10-11']},
 {'id':'python.exception.try_except','phase':'C','anchor':'## 3. 异常处理','title':'捕获指定异常','prerequisites':['python.type.convert'],'material_pages':[]},
 {'id':'python.exception.finally','phase':'C','anchor':'## 3. 异常处理','title':'finally清理路径','prerequisites':['python.exception.try_except'],'material_pages':[]},
 {'id':'python.class.instance','phase':'C','anchor':'## 4. 类、对象','title':'类与实例','prerequisites':['python.function.def_return'],'material_pages':[]},
 {'id':'python.object.self','phase':'C','anchor':'## 4. 类、对象','title':'self指向当前实例','prerequisites':['python.class.instance'],'material_pages':[]},
 {'id':'python.object.init','phase':'C','anchor':'## 4. 类、对象','title':'__init__初始化','prerequisites':['python.object.self'],'material_pages':[]},
 {'id':'python.oop.inheritance','phase':'C','anchor':'## 5. 继承','title':'子类继承父类','prerequisites':['python.object.init'],'material_pages':[]},
 {'id':'python.oop.super','phase':'C','anchor':'## 5. 继承','title':'super复用父类实现','prerequisites':['python.oop.inheritance'],'material_pages':[]},
]


def _cell_id(filename: str, index: int, kind: str, text: str) -> str:
    return hashlib.sha256(f'{filename}\0{index}\0{kind}\0{text}'.encode('utf-8')).hexdigest()[:8]


def _notebook(filename: str, phase: str, title: str, cells: list[tuple[str,str]]) -> dict:
    built=[]
    active_ids=[]
    for i,(kind,text) in enumerate(cells):
        if kind=='md' and text.startswith('## '):
            active_ids=[p['id'] for p in KNOWLEDGE_POINTS if p['phase']==phase and p['anchor'] in text]
        metadata={'ai_contest':{'knowledge_ids':active_ids.copy()}} if active_ids else {}
        built.append({'cell_type':'markdown' if kind=='md' else 'code',
                      'metadata':metadata,'source':text,'id':_cell_id(filename,i,kind,text),
                      **({'execution_count':None,'outputs':[]} if kind!='md' else {})})
    return {'cells':built,'metadata':{
        'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},
        'ai_contest':{'release':RELEASE_ID,'version':'v06-preview','day':0,'phase':phase,'title':title}},
        'nbformat':4,'nbformat_minor':5}


def build(target: Path) -> list[Path]:
    target=Path(target)
    target.mkdir(parents=True,exist_ok=True)
    files=[
      ('01_A_变量与数据.ipynb','A','A：数据、变量与容器',STAGE_A),
      ('02_B_流程与函数.ipynb','B','B：流程、切片与函数',STAGE_B),
      ('03_C_文件与对象.ipynb','C','C：模块、文件、异常与对象',STAGE_C),
    ]
    written=[]
    for filename,phase,title,cells in files:
        path=target/filename
        path.write_text(json.dumps(_notebook(filename,phase,title,cells),ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        written.append(path)
    return written


ROUTE_MD="""# Day00 今日学习路线（V0.6试运行预览）

这是给没有系统Python基础的一年级中职学生的三段式自学路径，可分三次完成；每段约45–80分钟。每段均可单独打开，但推荐A→B→C。本次按教师授权作为**试运行预览**发布；内容教研审核、自动评分和掌握度记分尚未完成。

1. **A 数据、变量与容器**：变量/类型、字符串与转换、print、list/tuple/dict。完成条件：独立编写成绩容器与类型转换小程序。
2. **B 流程、切片与函数**：if/for/range、索引/切片、def/return、lambda/列表推导。完成条件：独立写及格人数函数并测试边界。
3. **C 文件、异常与对象**：import、Path、CSV、异常、class/self/__init__/继承/super。完成条件：独立读自己的CSV、处理坏数据并编写父子类。

每段先阅读生活化解释和C/Python对照，再运行示例、修改输入、做即时理解题，最后完成无程序骨架的空白编程任务。保存Notebook后自行检查任务条件；本草稿尚无自动评分rubric，因此不会生成伪成绩或掌握度。

版本关系：Day00 V3是当前试运行预览；早期V2预览如已下发到学生目录应保留，不覆盖、不删除。Day01–Day19原release ID和学生文件保持不动；V3写入独立`Day00_V3`路径。
"""
SUMMARY_MD="""# Day00 Python基础知识点总结（V0.6试运行）

## A：数据
- 变量无需预先声明类型；`type(x)`检查类型。
- `int/float/str`转换会返回新值；格式不符合时可发生`ValueError`。
- `print(*objects, sep=' ', end='\\n')`默认空格分隔并换行。
- list有序可变；tuple有序常用于固定配置；dict按键查值。索引从0开始。

## B：流程
- `if/elif/else`按布尔条件选择；Python代码块由冒号和缩进组成。
- `range(start, stop, step)`包含start、不包含stop；默认start=0、step=1。
- 切片`seq[start:stop:step]`左闭右开；`[::-1]`反向。
- `def`定义可重用过程，`return`返回结果；没有显式return时结果为None。
- lambda只表达一个短表达式；列表推导创建新list。

## C：文件与对象
- `import`加载模块；`Path`组合、检查及打开路径；`csv.DictReader`按字段名读取字符串。
- 文件用`with`管理；只捕获预计异常（如FileNotFoundError/ValueError）。
- 类描述数据与行为；对象是实例；`self`指当前对象，`__init__`初始化属性。
- 子类用继承扩展父类；`super()`调用父类实现。

## 尚不要求
不要求元类、装饰器、异步、包发布、复杂算法或全部Python高级特性；这些不属于当前竞赛前置重点。
"""


def build_stage(stage_root: Path) -> tuple[list[Path],Path]:
    stage_root=Path(stage_root)
    curriculum=stage_root/'curriculum'
    release=curriculum/'releases'/RELEASE_ID
    written=build(release)
    (release/'00_今日学习路线.md').write_text(ROUTE_MD,encoding='utf-8')
    (release/'12_今日知识点总结.md').write_text(SUMMARY_MD,encoding='utf-8')
    data_dir=release/'data'
    data_dir.mkdir(parents=True,exist_ok=True)
    (data_dir/'day00_demo_scores.csv').write_text('name,score\\n小林,85\\n小周,92\\n小吴,八十\\n',encoding='utf-8')
    # Build a small ability-level registry pilot and bind each point to stable cell IDs.
    registry=[]
    for point in KNOWLEDGE_POINTS:
        refs=[]
        filename={'A':'01_A_变量与数据.ipynb','B':'02_B_流程与函数.ipynb','C':'03_C_文件与对象.ipynb'}[point['phase']]
        nb=json.loads((release/filename).read_text(encoding='utf-8'))
        for cell in nb['cells']:
            ids=cell.get('metadata',{}).get('ai_contest',{}).get('knowledge_ids',[])
            if point['id'] in ids:
                refs.append({'release_id':RELEASE_ID,'notebook':filename,'cell_id':cell['id']})
        registry.append({**point,'teacher_review_status':'pending','course_refs':refs,
                         'contest_refs':[],'grader_status':'not_configured'})
    knowledge_dir=curriculum/'knowledge'
    knowledge_dir.mkdir(parents=True,exist_ok=True)
    (knowledge_dir/'registry.json').write_text(json.dumps({'version':1,'knowledge_points':registry},
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    import sys
    sys.path.insert(0,str(ROOT/'shared'))
    import course_manifest
    entry={'release_id':RELEASE_ID,'module':'module1','day':0,'title':'Python基础三阶段（试运行预览）',
           'description':'零基础前置A/B/C，可分段独立学习；本试运行无自动评分，不计入成绩或掌握度。','version':'3',
           'destination':'模块零Python基础/Day00_V3','knowledge_points':['Python基础-A数据与容器','Python基础-B流程与函数','Python基础-C文件与对象'],
           'prerequisites':[],'notebooks':[p.name for p in written],
           'datasets':['data/day00_demo_scores.csv'],'estimated_minutes':180,'difficulty':'入门',
           'checksum':course_manifest.tree_checksum(str(release)),
           'quality_gates':[{'result':'NOT RUN','reason':'draft; await teacher review and gated execution'}],
           'published':False}
    manifest={'version':1,'releases':[entry]}
    manifest_path=curriculum/'manifest.json'
    manifest_path.parent.mkdir(parents=True,exist_ok=True)
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    old_release_ids=['day01-numpy-v1','day02-pandas-v1','day03-data-cleaning','day04-boolean-iqr',
      'day05-feature-engineering','day06-matplotlib','day07-seaborn','day08-sklearn','day09-module1-mock',
      'day10-opencv-basics','day11-opencv-morphology','day12-opencv-contours-template','day13-opencv-card-digits',
      'day14-pytorch-tensor','day15-pytorch-dataset','day16-pytorch-cnn','day17-pytorch-training',
      'day18-pytorch-save-eval','day19-pytorch-predict']
    mapping={'status':'preview-release; existing published releases are not replaced',
             'new_release_id':RELEASE_ID,'old_day00_release_id':'day00-python-foundations-v2',
             'existing_day01_day19':{rid:{'legacy_release_id':rid,'v06_replacement_id':None,
                 'status':'unchanged; no V2 replacement has been built'} for rid in old_release_ids}}
    map_path=stage_root/'legacy_course_id_map.json'
    map_path.write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    readme=stage_root/'README.md'
    readme.write_text('# V0.6 staging\n\n此目录保存Day00未发布草稿副本（staging manifest仍published=false），位于生产curriculum bind mount之外。生产另有教师授权的UNVERIFIED Day00无评分preview release；修改此staging副本不会自动更新生产。其余V0.6功能仍未部署。\n',encoding='utf-8')
    return written,manifest_path


def staging_root() -> Path:
    return ROOT/'staging/v06'


def main() -> None:
    destination=staging_root()
    written,manifest_path=build_stage(destination)
    release=destination/'curriculum/releases'/RELEASE_ID
    print(f'Built un-published V0.6 draft in {release.relative_to(ROOT)}')
    for path in written:print(path.name)
    print('route: 00_今日学习路线.md; summary: 12_今日知识点总结.md')
    print(f'staging manifest: {manifest_path.relative_to(ROOT)} (published=false)')
    print('This command only rebuilds the staging tree; its manifest remains published=false and it does not mutate production.')


if __name__=='__main__':
    main()
