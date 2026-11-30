# 模块一逐题题干审计（当前PARTIAL）

本报告对应当前生产manifest中的模块一63份Notebook（Day00 V3、学生组Module1样题、Day01–Day09）。逐题原始提示/代码cell锚点见`reports/v06/module1_question_inventory.json`；审计脚本`tools/courses/audit_module1_questions_v06.py`只读Notebook，不运行学生代码。

## 自动扫描结果（启发式，需人工复核）

- 识别331个代码填空位置；其中115处触发题意启发式检查：76处未在同一代码行组识别到文字提示、27处可能缺输出/验收条件、11处重复词、2处lambda条件规则不清。不同标记可重叠。
- **Day09 是高优先级**：旧`03/04/05/07/08`练习有59处代码空位对应`# <n>`后无任务提示；限时测试里连续裸编号；此外旧讲解在同一条建模流程中先对完整数据fit scaler再划分，并将重复编码的`ChurnFlag`保留到X，存在数据泄漏。
- Day06/07/08另有若干参数题仅写`# <n>`、缺少要填写的参数用途或边界；见逐题JSON。
- 学生组样题Notebook有16处在代码旁没有自然语言提示，但原PDF任务书有详细要求，因此不把这16处直接判作原题不清；需在课程路线中引用PDF对应任务页。
- 启发式会漏掉Markdown前文已有的提示，也会把语义上清楚但未写在同一行的内容标成候选；表中flags不是教师已确认缺陷。

## Day09 V2版本化修订（仅staging，未发布）

位置：`staging/v06/module1-v2/curriculum/releases/day09-module1-mock-v2/`，独立release ID，stage manifest `published=false`。旧Day09目录、manifest ID、学生Notebook和成绩均未修改。

- 增加00路线、01前置复习、03代码阅读输出预测、09真正独立编程、12总结；旧文件按版本映射改为02详细讲解、04函数、05参数、06完整补全、07错误修复、08引导实训、10限时测试。动态错题强化11明确未实现，不用静态文件假冒。
- 10限时测试明确17个编号任务（19个代码空位，其中标准化题分成训练/测试两表达式），每项说明API作用/参数/预期条件；将ChurnFlag从X排除以防标签泄漏，并修正先划分再fit scaler顺序。
- V2讲解改为先分train/test，再只对训练集fit StandardScaler、测试集只transform；从X移除`ChurnFlag`及One-Hot目标列，避免目标泄漏。旧发布Day09中仍保留原顺序/内容，V2没有伪装成已替换。
- 09独立编程只有任务背景/输入输出/限制/自查条件和空白code cell，无完整程序骨架；当前无自动评分，不声称掌握。
- 仍待教师审核V2知识点/独立题评分标准、参考答案质量门、四学生Jupyter保存和执行安全测试。质量门标NOT RUN、草稿未发布。

## 当前已做的其他提示修订

- Day05 `<1>`现在说明订单金额、精确阈值和199/200边界；其他提示有输入/输出/条件；引导式实训与无骨架独立任务区分。
- Day01 V2独立讲解补了CSV分隔符/表头、NaN替换限制、axis/shape、反向切片；旧题和文件不变。
- Day01/Day05/Day09的V2试点均在`staging/v06`。Day02–Day04、Day06–Day08另有提示/前置说明修订副本；这些patch版在`staging/v06/module1-prompt-revisions-r2/`，可执行代码token不变。
- 新增整合包`staging/v06/module1-autonomy-v2/`：Day01–Day09各一个独立V2 release，新增无完整代码骨架的`09_独立编程.ipynb`。release全为published=false，尚无评分rubric/人工评分标准，不写成绩；root生产Day01–Day09及现有学生文件未改。

## 测试

- PASS：`tests.unit.test_module1_clarity`覆盖63份清点、Day01/Day05修订不覆盖旧版/不改旧练习代码等。
- PASS：`tests.unit.test_day09_clarity_v06` 4项覆盖10个V2文件、题干标记、X无目标列、训练集fit顺序、空白无骨架独立任务、manifest checksum和旧release不变。
- PASS：Day09 V2前置复习/详细讲解/代码阅读/独立编程Notebook在隔离Notebook镜像运行0 errors。
- PASS：用不入库的临时参考填法验证Day09 V2限时Notebook，包含准确率阈值的全部断言通过、0 error outputs；答案只在`/tmp`测试副本，未保存到发布Notebook/仓库。生产旧版/真实学生数据未修改。
- PASS：`tests.unit.test_module1_prompt_patches_v06` 2项验证Day02–Day04、Day06–Day08六个提示副本保持可执行Python token不变。
- PASS：九个V2 release的知识点讲解（Day01–Day09）在离线Notebook镜像分别执行，0 error outputs；Day09详细讲解32 cells。九份无代码骨架独立任务Notebook运行空白代码单元后0 errors；不等于学生解法验证。
- PASS：`tests.unit.test_module1_independent_v06` 2项验证manifest均published=false、空白代码单元、checksums和源stage不变；host unit 132项，127 PASS、5因缺SQLAlchemy SKIP。
- NOT RUN：其余模块一题目逐项教师审核、全部参考答案/错误变式运行、独立题评分标准、Day01–Day09整套质量门、真实学生试读、生产发布/浏览器和四人并发。
