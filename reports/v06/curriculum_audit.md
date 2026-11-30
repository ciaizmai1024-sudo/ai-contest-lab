# V0.6已发布课程内容审计（Day00增量发布前基线）

**状态：PARTIAL**。这份基线在Day00试运行发布前，对当时manifest全部132份Notebook做了结构与内容索引；针对Day01、Day16、Python前置与样题/教材做定向人工核对。报告把机器统计、明确发现和仍需教师逐项审核分开；统计不能代替教学审校。基线逐本JSON为`curriculum_audit_inventory.json`；可复跑`python3 tools/courses/audit_curriculum.py --json`。

**后续变化：**按用户明确指示，Day00 A/B/C V3未评分试运行预览已单独增量加入生产manifest（UNVERIFIED）；早期V2已撤回但保留文件/潜在学生副本。当前manifest为23个published release/135个Notebook（JSON中另有unpublished V2记录）；Day00新增3份，历史Day01–Day19和样题release不变。最新盘点在`curriculum_audit_inventory_after_day00.json`。生产不含V0.6 grader、LearningEvent、工作台或其他未完成页面。

## 基线清点范围与来源

- 预发布基线`curriculum/manifest.json`：22个published release、132个Notebook；19个日课程release（Day01–Day19，缺Day00/20）及3个样题release；清单文件均存在，未发现符号链接或清单路径逃逸。
- 基线实际解析132份nbformat 4 JSON：379个Markdown cell、512个code cell，共891个；Day00发布后当前清单对应135 Notebook。Day01–Day19生成器/模板参照`tools/courses/daykit.py`、`tools/courses/nbkit.py`、`tools/courses/day*.py`、`tools/courses/run_gates.py`；历史质量门结果另见`reports/courses/`，本轮没有重跑19天全部gate。
- 学生组、职工组竞赛PDF文本与现有分析：`references/学生组样题.pdf`、`references/职工组样题.pdf`、`docs/raw/*.txt`、`docs/sample_analysis_*.md`、`reports/sample_coverage.md`。电子教材只读学生版`curriculum/materials/public/*.pdf`与10份配套Notebook；没有读取教师答案PDF。
- 附加10份电子教材Notebook不在课程manifest分母中。

## 全课程实质内容统计

| 已发布文件类别 | Notebook | Markdown cell | Code cell | 代码空位/说明占位符 | 解释 |
|---|---:|---:|---:|---:|---|
| 知识点讲解 | 19 | 137 | 120 | 0 | 平均每本约 7.2 个 Markdown / 6.3 个代码 cell；cell 数不代表每个知识点讲透 |
| 函数名填空 | 17 | 17 | 46 | 90个代码空 | Day01/02使用混合“代码填空”，未按函数名分类 |
| 参数填空 | 17 | 17 | 49 | 103个代码空 | 同上 |
| 完整代码补全 | 17 | 17 | 46 | 81个代码空 | 另有1个Markdown说明中的`____`，不是题目 |
| 错误修复 | 19 | 114 | 95 | 0 | 共 95 个代码修复片段，约每课 5 个；并非独立编程 |
| “独立实训” | 19 | 19 | 60 | 106个代码空 | **19/19 均含代码空位和既有程序骨架，当前没有一题满足真正独立编程定义** |
| 限时测试 | 19 | 19 | 56 | 108个代码空 | 以给定框架/填空为主 |
| Day01/02混合代码填空 | 2 | 2 | 5 | 19个代码空 | 每本另有1个Markdown说明用`____`；文件名无法区分层级 |
| 样题Notebook | 3 | 37 | 35 | 61个代码空+2个说明占位符 | 大型任务复刻，不等同于日练习题数 |

Day01–19合计 507 个代码答案空位，另有3个Markdown说明占位符（不计题）；三个样题Notebook合计61个代码空位、2个说明占位符。全132本共568个代码空位、5个说明占位符。题目数不能从空位直接推出。当前没有统一的、可重放的跨任务变式ID/变式模板登记；因此“可复现变式题”计 **0 条有结构化声明**，不据变量替换推断变式覆盖。

manifest共147次知识标签引用、125个不同标签；现有问库topic registry有97个topic。二者都是现有标签/主题，**不能等同于至少60个教师审定的函数级/参数级能力点**。manifest没有为每个Notebook cell/题目建立完整的前置知识、教材页码、竞赛步骤及评卷ID链接。

### 每个知识点的练习覆盖

- 在未绑定稳定能力ID的旧课中，能核验的“知识点ID→练习题/Notebook cell”关系为 **0条**（Day01四份评分Notebook的25道题有单独knowledge_ids，是有限例外，不代表132本全面覆盖）。
- 因此不把一个Day级填空总数平均摊到manifest标签，伪造“每个知识点X题”。上表按每日release报告实际讲解cell和每类练习代码空位；这是当前能证明的粒度。
- Day00 V3 staging pilot的32个能力ID有稳定cell引用，但题目ID、每点实际题目数、跨点独立变式覆盖仍未配齐；审核状态pending。

## 每日内容密度与练习形式

`讲解`列为实际 Markdown/code cell 数；各练习列为填空数量，非题目数量。`混合`说明尚未结构化分级。

| 日 | release | manifest 标签 | 讲解 M/C | 函数名空 | 参数空 | 完整代码空 | 实训空 | 限时空 | 备注 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 01 | `day01-numpy-v1` | 6 | 10/8 | 混合 | 混合 | 混合 | 5 | 6 | `03_代码填空`9个代码空，另有1个说明占位符；重点问题见下 |
| 02 | `day02-pandas-v1` | 8 | 7/5 | 混合 | 混合 | 混合 | 6 | 6 | `03_代码填空`10个代码空，另有1个说明占位符；无阶段化Python前置 |
| 03 | `day03-data-cleaning` | 7 | 8/6 | 6 | 6 | 6 | 6 | 6 | `to_numeric/errors`等需与前置统一 |
| 04 | `day04-boolean-iqr` | 5 | 7/5 | 5 | 6 | 5 | 5 | 6 | 布尔索引/IQR |
| 05 | `day05-feature-engineering` | 5 | 8/6 | 5 | 6 | 5 | 6 | 6 | `apply/lambda`要求先掌握Python函数语法 |
| 06 | `day06-matplotlib` | 6 | 8/7 | 6 | 6 | 5 | 5 | 5 | |
| 07 | `day07-seaborn` | 6 | 7/6 | 6 | 9 | 5 | 6 | 6 | |
| 08 | `day08-sklearn` | 5 | 8/7 | 7 | 7 | 6 | 8 | 6 | |
| 09 | `day09-module1-mock` | 6 | 15/17 | 9 | 10 | 9 | 14 | 17 | 步骤讲解/填空复习，不是完整强度模拟卷 |
| 10 | `day10-opencv-basics` | 8 | 8/7 | 5 | 5 | 5 | 7 | 8 | |
| 11 | `day11-opencv-morphology` | 9 | 7/6 | 5 | 6 | 5 | 5 | 5 | |
| 12 | `day12-opencv-contours-template` | 8 | 6/5 | 5 | 5 | 4 | 5 | 5 | |
| 13 | `day13-opencv-card-digits` | 7 | 6/6 | 4 | 6 | 4 | 2 | 3 | 两个实训空仍不是无骨架编程 |
| 14 | `day14-pytorch-tensor` | 7 | 6/6 | 4 | 5 | 4 | 4 | 4 | Python类/函数前置未在日课程建立 |
| 15 | `day15-pytorch-dataset` | 7 | 6/6 | 3 | 5 | 4 | 4 | 3 | |
| 16 | `day16-pytorch-cnn` | 7 | 5/4 | 6 | 9 | 3 | 4 | 3 | 引用尚未发布的Day20 |
| 17 | `day17-pytorch-training` | 8 | 6/5 | 5 | 4 | 5 | 5 | 5 | 随机Tensor仅验证流程，已有免责声明 |
| 18 | `day18-pytorch-save-eval` | 8 | 5/5 | 4 | 4 | 4 | 4 | 4 | |
| 19 | `day19-pytorch-predict` | 9 | 4/3 | 5 | 4 | 3 | 5 | 4 | |

## 生成器与质量门

- 对`tools/courses/day*.py` 20个脚本逐个做了Python语法解析（无脚本执行）；生成Notebook解析结果与manifest内容结构交叉清点一致。Day01/16/17生成器及其学生Notebook做了定向比对。
- **答案泄露风险（BLOCKER，遗留）**：20/20个已跟踪的旧`tools/courses/day*.py`都含至少一个教学填空标记，生成器源码内承载学生空位对应的完整教学参考表达式。`teacher_resources/`被ignore并不能消除Git里生成器源码泄露。报告不复述答案内容。V0.6新隐藏测试/正式答案不得沿用这一公开存答案的模式；是否清理旧Git历史需教师/管理员决策，不能擅自重写公开历史。
- 现有`daykit.py`生成`01_知识点讲解`和旧版03–08练习组；`nbkit.py`用三类填空标记，要求单行最多一个空。此构造方便师生Notebook单元对齐，但没有问题ID/能力级先修/独立编程/错误taxonomy等v06结构。
- `run_gates.py`已有学生/教师答案配对、错误修复、讲解运行及泄露检查；**本轮没有重跑全部19天quality gate**。门禁不检查“API先讲后练”、知识讲解深度、真实独立编程、变式差异或评分覆盖率。
- 新Day00生成器独立放在`tools/courses/build_day00_v06.py`，为稳定cell ID和`published=false`stage manifest而不调用旧的随机ID构造；后续需把日课V2结构抽成通用生成器，避免每一天复制大段逻辑。

## 练习、评卷与学习记录审计

- Day01–19各有“独立实训”文件，但 19 份都有 2–14 个 `____` 以及预先给出的代码单元/程序结构。按“无完整程序骨架、学生自主读数据/定义变量/处理/训练/保存”的验收标准，真正独立编程题为 **0**；它们应改称引导式实训。
- 现有自动评分注册为 4/132（3.03%），全部是 Day01 AST 规则；执行型评分 **0**。是否“适合自动评分”的分母尚未按讲解/AST/执行/混合/人工分类，不能以132简单声称覆盖率达标。
- 当前grader worker扫描manifest允许列表中的**已登记项**，所以不是全132学习事件采集；无规则Notebook没有一致的首次下发、自动保存、输出变化与真实代码变化追加事件。`NotebookProgress`有最新状态，评分任务/快照只保留新代码哈希评分记录；无法把每次无评分的自动保存重建为历史。
- `PracticeAction`、`ReviewState`有独立答题/复习证据，但不是统一LearningEvent；材料、实验、Notebook所有课程的用户级追加式事件闭环及日期回溯仍未完成。不能把首次下发、文件mtime或打开Notebook视为完成/掌握。
- 当前教师日报主要围绕文件mtime及4个评分项；缺少计划任务数、首次完成、已通过、各日评卷次数、练习答题、独立变式、待辅导知识点及按事件日过滤的7/30天趋势。

## 明确教学缺口与内容问题

### 全课程“练习API未在累计讲解Markdown显式点名”的候选项

只读API字面扫描将 **9个候选**列入人工复核：Day01 `genfromtxt`、`nan_to_num`、`.sum(axis=...)`；Day05 `groupby`、`value_counts`、列表推导式；Day10 `cv2.cvtColor`；Day16 `super()`；Day17 `SGD`。此规则是字面启发式，可能把同义中文说明误报，也无法发现学生空位中被遮挡的API；它不等于9个已确认教学错误。已人工确认/重点标记Day01 API未讲和Day16不存在Day20；其他候选仍需教研人员核对教材/前序课/练习。

### Day01 NumPy（优先修正）

当前 `01_知识点讲解.ipynb` 10个Markdown/8个代码cell，介绍数组、shape、索引、axis、布尔索引、`np.nan`、`np.isnan`、`np.argsort`。实际使用/教学不平衡：

- `03_代码填空`混合9空；`06_独立实训`有5空。实训实际调用 `np.genfromtxt(fname, delimiter=',', skip_header=1)`、`np.nanmean`、`np.nan_to_num(..., nan=-1)`、负步长反向切片`[::-1]`。这些API/参数/语法未在Day01讲解Markdown解释；`np.nanmean`只在代码里演示，没有签名、axis/返回shape说明。
- 缺失处置算法的实际检查在隔离Notebook镜像 NumPy 2.2.6 做过：CSV产生12×3数组、每列1个NaN；`nanmean(axis=0)`为 `[77.091, 80.0, 76.091]`；`nan_to_num(nan=-1)`后倒序argsort把缺失位置放最后。该probe验证的是示例计算，不替代课程质量门。
- 教材其实有对应说明：60页速训手册第8页 `isnan/nanmean/nan_to_num`、第9页 `argsort/[::-1]`、第10页 `genfromtxt/delimiter/skip_header`；123页学生教程第6、17、19–20页也有相关章节。问题是这些教材知识没有接入Day01前置路线/即时测试，并非资料中完全不存在。
- 需在Day01 V2拆成可独立教学点：CSV路径和当前工作目录；`delimiter`、`skip_header`、空字段语义；`nanmean(axis)`的输入/输出shape；`nan_to_num(nan=-1)`为什么选哨兵值；`[::-1]`的start/stop/step和缺失成绩排序边界。

### Day16 / Day20

`day16-pytorch-cnn/01_知识点讲解.ipynb`最后的常见错误段写“Day20的快速训练会用小batch和少量epoch”。manifest中只有Day01–Day19及三个样题release，**不存在Day20 release**。该引用目前是断链；V2课程不能依赖未发布课程。PyTorch类继承、`__init__`、`super()`、`forward()`等也出现在后续课程代码里，但日课程此前没有Day00系统前置。

### Python前置与教学结构

已有教材附赠 `01_Python必备基础.ipynb` 覆盖变量/类型、容器、切片、循环、条件、函数/lambda/列表推导、Path和random；这是有用补充，但不是manifest里的必修Day00，缺C语言对照、读CSV、异常处理、类/对象/继承的系统练习，不能假设所有初学者都先完成。

所有19个讲解Notebook都有可执行示例代码，但当前没有统一的知识点章节schema确保每个核心点都给出“为什么、生活解释、语法/参数默认值、返回类型/shape、逐行解释、修改输入、典型错误/异常、样题步骤、即时测试”。错误修复独立成文件，不保证在讲解后按概念及时回链。Day01/02的混合填空命名也不符合后续训练层次。

## 知识点与样题映射基线

- 样题分析确认：学生组Module1是Telco数据分析13个步骤；Module2为ImageFolder/CNN天气分类；Module3为OpenCV银行卡数字处理。当前 mappings 见 `reports/sample_coverage.md` 与 `docs/sample_analysis_student.md`。
- 教材页码已有部分证据；新能力ID要从API/参数级定义，不复用125个manifest文字标签来虚报覆盖。第一批教材页码候选：NumPy上方Day01列表；PyTorch `Conv2d/Linear`速训手册51–60页、123页学生教程96–113页；正式逐点映射尚未完成。
- `curriculum/knowledge/registry.json`里的97个题库topic是旧题目主题索引，不能替代函数级先修图；`curriculum/grading/notebooks.json`当前仅有Day01四个AST定义。

## 本轮后续顺序

1. Day00 A/B/C三阶段Python基础已作为未评分UNVERIFIED试运行版增量发布；32个ID仍待教师审核，未假设一年级学生已可独立写Day16类。
2. Day01升级版补齐上列API/切片/CSV讲解与无骨架实训，采用新release ID，原Day01文件不覆盖；Day16引用改指向已发布课程ID或Day20 V2完成后再引用。
3. 逐日以版本化incremental release扩展学习目标、topic/function-level ID、题型/测试/变式与隐藏评分规则；每一阶段分别执行生成/质量门/真实Notebook镜像校验。Day00根manifest项质量状态为UNVERIFIED，不是正式验收。
4. LearningEvent和教师统计必须按真实发生时间追加；先做保存/评卷事件schema及历史事件不伪造策略，再完成全manifest扫描。
5. 执行型grader必须单独有资源限制/隔离设计；本轮并未实现或运行学生任意代码。
