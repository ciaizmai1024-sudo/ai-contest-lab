# AI Contest Lab V0.6阶段报告（首轮，PARTIAL）

## 基线/安全

- 用户给定基线`711b38506feda4fa90f881392c40d58bf638e626`。执行`git status`、`git fetch origin`、`git pull --ff-only origin master`；分支干净且已是最新，没有reset或覆盖本地工作。
- Day00 A/B/C在教师明确要求后作为有限试运行发布；不等于V0.6全量上线。当前V3 release共6个文件（3 Notebook/路线/总结/CSV），root manifest 23个published releases/135 Notebook entries，quality UNVERIFIED、自动评分关闭。V2早期版本已撤回但保留root release/可能的个人副本；Day00发布无DB迁移/用户目录批量写。随后针对404只重建Portal做URL热修，Hub/nginx/Postgres未重启。

## 实际完成

1. 新增只读审计工具`tools/courses/audit_curriculum.py`并解析发布Day00前132份Notebook；22 releases（19日课+3样题），不存在缺失文件。发布后生产manifest为23个release/135本，最新逐本机器索引在`reports/v06/curriculum_audit_inventory_after_day00.json`。
2. 对旧Day01–Day19课程的19份“独立实训”逐本审计，仍全部有代码空位，V0.5设计范围内无骨架独立题为0；Day00 V3另有3个未评分空白练习，Day01–Day09的9个无骨架任务目前只在V2 staging，均无grader/教师评分标准。执行型评卷0。
3. 核对Day01的`genfromtxt/delimiter/skip_header`、`nan_to_num/nanmean`、`[::-1]`在Day01讲解缺解释但在学生教材已有页码；用Notebook镜像NumPy 2.2.6对CSV结果进行隔离实际计算验证。发现Day16引用不存在的Day20 release。
4. Day00 V3 A/B/C三阶段课程附路线/总结和一个不覆盖的CSV样例；旧Day01–Day19 release ID/内容不变。生产manifest显示3个易读阶段标签。stage registry含32个cell链接能力试点ID，全部pending审核，不计正式能力点。学生编程单元有真正空白编辑区；无自动分数或掌握度。
5. 模块一题意审计定位Day09原59处裸题号；新增Day09 V2修复标签/Scaler泄漏。另在`staging/v06/module1-autonomy-v2/`整合Day01–Day09九个V2 draft。6. 官方样题对齐首轮PARTIAL：Day19接口修复、Day09双流程、Day05四十道分层题草稿；11个课程/样题inline backend overlay；官方映射仍不完整。所有V2均published=false、质量门NOT RUN，生产旧课与学生文件未变。详情见`reports/v06/official_sample_alignment.md`。

## 测试

- 课程审计单测3项PASS；Day00生成器单测2项PASS；course manifest权限单测1项PASS。
- Day00三本Notebook使用`ai-contest-notebook:stable`、无网络、1 CPU/1GiB隔离执行：A/B/C各0 error output。
- 最新host完整unit运行144项，139 PASS、5项因host无SQLAlchemy而SKIP；5项worker SQL tests另在Portal镜像测试中PASS。生产`/courses/`及Day00详情只读Smoke PASS；临时目录Seeder测试6文件只复制一次且不覆盖修改。404热修后student-connect指向`/user/`，Nginx `/user` API200/WebSocket101观察通过；`tools/publish_course --check` 23 published releases PASS，healthz本机/公网200。执行型评卷0。
- Playwright真实浏览器、4学生真实JupyterHub并发、PyCharm保存：本轮NOT RUN。没有批量写真实学生Home；下次学生登录时Seeder才会add-only复制V3。V2如曾被学生获取则保留，不删除。

## 尚未完成/不宣称达标

全课程逐知识点教师审校、≥60教师审核函数/参数能力点、Day01/Day16 V2增量发布、Day02–Day20深度重构、执行型grader sandbox、统一追加式LearningEvent、教师完整每日统计/7天/30天曲线、个性化学习计划和14天复习仍未实现。Day00已作为UNVERIFIED无评分预览发布，仍未完成逐点教师审核；Day09 V2仅在staging，旧release不变；没有执行型评分或安全承诺。另发现公开Git跟踪的旧课程生成器包含参考填空内容（见KNOWN_ISSUES #64）；需管理员决策，未擅自改写历史。

部署细节/回滚：`deployment_smoke.md`、`docs/V06部署与回滚.md`。报告明细：`curriculum_audit.md`、`knowledge_coverage.md`、`daily_learning.md`、`notebook_grading.md`、`learning_events.md`、`personalized_review.md`、`concurrency_test.md`。
