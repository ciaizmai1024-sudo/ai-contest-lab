# V0.6 知识点覆盖基线

**状态：PARTIAL。** 这份报告是ID设计与教材页码起点，不是“60个教师审核能力点已完成”。根manifest有125个不同文字标签（147次引用），旧问库topic registry有97个topic；两者均不是已审核函数/关键参数能力点清单。Day00 V3 staging registry试建32个细粒度ID并绑定稳定cell ID；所有ID均为`teacher_review_status=pending`，不计正式能力点覆盖。该registry未部署为Portal的正式master registry。

## Day00草案知识范围

`staging/v06/curriculum/releases/day00-python-foundations-v3`分A/B/C三个Notebook；课程预览已发布但无评分；32个试点ID只存在stage registry，不在正式master registry：

- A：变量、基本类型、字符串/转换、print、list/tuple/dict。
- B：if、for/range、索引切片、def/return/default argument、lambda、列表推导式。
- C：模块导入、Path、CSV、异常、类/对象/self/__init__/继承/super。

Stage registry共32个试点ID（A8/B10/C14），含前置ID、课程文件/稳定cell ID、可核实教材页候选与教师审核状态；32/32已有Notebook cell evidence、正式审核数0。题目/竞赛步骤/隐藏grader链接仍未完成。

## 函数/参数级候选ID（待教师确认）

以下条目来自已发布课程、学生教材和学生组样题，不代表已完成映射：

| 候选能力ID | 课程/样题证据 | 学生教材参考 | 当前缺口 |
|---|---|---|---|
| `numpy.nanmean.axis` | Day01缺失值按列平均 | 60页手册p8；123页学生教程p17 | Day01讲解只代码演示，无签名/axis输出shape讲解 |
| `numpy.nan_to_num.nan` | Day01排序时把NaN替换为-1 | 60页p8；123页p17 | Day01无默认行为/`nan=-1`选择/哨兵值教学 |
| `numpy.genfromtxt.delimiter` | Day01 CSV数组导入 | 60页p10；123页p20 | 课程讲解无CSV前置与路径练习 |
| `numpy.genfromtxt.skip_header` | Day01跳过表头 | 60页p10；123页p20 | 参数及默认值未纳入日课 |
| `numpy.slice.step` | Day01逆序排名`[::-1]` | 123页p6；60页p9 | Day01只讲基本切片，负步长未解释 |
| `numpy.argsort` | Day01/Day09随机森林排名 | 60页p9；123页p19 | 需要区分索引、稳定并列/排序方向 |
| `pandas.to_numeric.errors` | Day03数据清洗 | 123页p28 | `errors='coerce'`及默认raise需统一教学/测试 |
| `opencv.findContours.mode` | Day12/13轮廓提取 | 123页学生教程p75–87 | 返回签名需按安装OpenCV版本核验 |
| `torch.Conv2d.padding` | Day16 CNN及天气分类样题 | 60页p51–54；123页p106 | 教学复刻padding=2与任务书参数须区分 |
| `torch.Linear.in_features` | Day16 flatten=60000 | 60页p53–56；123页p96–99 | 应逐层形状验证，不只背维度常数 |
| `torch.backward` | Day17训练五步 | 123页p108、112–113 | 需要Tensor/梯度图前置与参数变化可视化 |

上述页码按学生PDF文本页序（123页版）和目录版式抽取；教师仍需逐点确认页码与对应讲解内容，不能直接视为已审核映射。

## 覆盖目标与限制

- 核心目标至少60个能力点；当前“教师审定函数/参数级能力点：0（V0.6待建）”。
- 以上候选点需要增加前置ID、课程讲解cell ID、精确教材页、问库稳定qid、Notebook rubric question ID、互动实验/竞赛样题步骤和适用训练级别。
- 暂不将 `knowledge_registry.json` 的原topic导入为能力点；兼容旧topic/qid但保持语义独立。
