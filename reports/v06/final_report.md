# AI Contest Lab V0.6阶段报告（首轮，PARTIAL）

## 基线/安全

- 用户给定基线`711b38506feda4fa90f881392c40d58bf638e626`。执行`git status`、`git fetch origin`、`git pull --ff-only origin master`；分支干净且已是最新，没有reset或覆盖本地工作。
- 生产环境保持不变。新增课程草稿放在`staging/v06/`，该路径不在生产Portal/Hub的`./curriculum` bind mount中；没有编辑生产manifest、既有release、学生Notebook、生产服务或数据库。

## 实际完成

1. 新增只读审计工具`tools/courses/audit_curriculum.py`并解析manifest全部132份Notebook；22 releases（19日课+3样题），不存在缺失文件。结构内容和逐本机器索引在`reports/v06/curriculum_audit.md`与`reports/v06/curriculum_audit_inventory.json`中。
2. 审计得到125个manifest表面标签（147次引用），19个讲解Notebook共137 Markdown/120代码cell；各类填空/错误修复数量按文件列于审计报告。19份“独立实训”全部仍有代码空位，真正无骨架独立编程题为0；实际执行型评卷0。
3. 核对Day01的`genfromtxt/delimiter/skip_header`、`nan_to_num/nanmean`、`[::-1]`在Day01讲解缺解释但在学生教材已有页码；用Notebook镜像NumPy 2.2.6对CSV结果进行隔离实际计算验证。发现Day16引用不存在的Day20 release。
4. 新增未发布的Day00 A/B/C三阶段课程草稿及route/summary/manifest/旧ID映射，保留旧Day01–19 release ID与学生文件。附31个试点能力ID，逐点链接稳定cell IDs、前置关系和候选教材页；全部teacher_review_status=pending，正式审核0。学生编程单元有真实空白编辑区；无代码骨架；不伪造自动成绩。

## 测试

- 课程审计单测3项PASS；Day00生成器单测2项PASS（ID映射保持、内容重建确定性、staged checksum）。
- Day00三本Notebook使用`ai-contest-notebook:stable`、无网络、1 CPU/1GiB隔离执行：A/B/C各0 error output。
- 最新host完整unit运行119项，114 PASS、5项因host无SQLAlchemy而SKIP；5项worker SQL tests另在Portal镜像测试中PASS。执行型评卷0。本报告不将测试结果冒充V0.6全面验收。
- Playwright真实浏览器、4学生真实JupyterHub并发、PyCharm保存：本轮NOT RUN。

## 尚未完成/不宣称达标

全课程逐知识点教师审校、≥60教师审核函数/参数能力点、Day01/Day16 V2增量发布、Day02–Day20深度重构、执行型grader sandbox、统一追加式LearningEvent、教师完整每日统计/7天/30天曲线、个性化学习计划和14天复习仍未实现。Day00仍是未发布草稿；没有执行型评分或安全承诺。另发现公开Git跟踪的旧课程生成器包含参考填空内容（见KNOWN_ISSUES #64）；需管理员决策，未擅自改写历史。

报告明细：`curriculum_audit.md`、`knowledge_coverage.md`、`daily_learning.md`、`notebook_grading.md`、`learning_events.md`、`personalized_review.md`、`concurrency_test.md`。
