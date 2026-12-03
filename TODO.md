# V0.3 TODO (actual status as of 2026-11-28)

## P0: Host capacity / notebook availability
- [x] Capture baseline and resource snapshot (`reports/v03/baseline.md`, `host_resources.json`).
- [x] Add JupyterHub `/hub/health` healthcheck and nginx healthy dependency.
- [x] Add Chinese `/user/` startup retry page for expected backend readiness 502/503/504.
- [x] Add host memory/disk admission, ephemeral GPU telemetry probe, VRAM floor, CPU fallback reason and GPU reservation release on start success/failure.
- [x] Teacher-only aggregate resource view and current snapshot storage.
- [ ] Continue monitoring root disk. Current `df` is 38% used (earlier 96% was historical); user-set critical threshold remains 98% plus 5GiB minimum free. No prune/unknown data deletion.
- [ ] After disk remediation: repeat 10 sequential start/stop, failed-start retry, Hub/Portal restart, reconnect, and a controlled concurrency suite. No load test during current capacity condition.
- [ ] Add periodic host metrics sampler and spawn-state reconciliation (current snapshots update when spawn admission runs; no continuous scheduler).
- [ ] Verify student-facing restart recovery across a real network disconnect/browser session.

## Module 3 OpenCV (Day10–Day13)
- [x] Day10 image/NumPy/BGR-RGB/resize/ROI.
- [x] Day11 threshold, morphology, Sobel/Scharr.
- [x] Day12 contours, bounding boxes, template matching.
- [x] Day13 complete synthetic digit segmentation + template recognition; multiple independent strings.
- [x] Each day published via manifest; nine quality checks PASS; actual OpenCV image operations executed in the notebook image.
- [x] Add 50 OpenCV questions; subset validator 50/50, 0 failures.
- [ ] Add more realistic camera distortion/tilt/noise variants and explicit sample-PDF field-by-field coverage report.

## Module 2 PyTorch (Day14–Day20)
- [x] Day14 Tensor basics, shape/device/indexing.
- [x] Day15 transforms/ImageFolder/80-20 random_split/DataLoader using generated images, clearly marked synthetic.
- [x] Day16 CNN shapes for input 3×200×200 and 24×50×50 flatten dimension.
- [x] Day17 CPU-compatible CrossEntropy/SGD training step, weight update verified.
- [x] Day18 eval/accuracy/state_dict/save/load (`weights_only=True`, `map_location`).
- [x] Day19 `predict_image` pipeline and generated image inference.
- [x] Student-group Module2 package published; CUDA training actually executed on RTX3080, then clean CPU execution; two actual state_dict files and multi-image synthetic test verified. No real-weather accuracy claim.
- [x] Day14–Day19 packages each 9/9 quality gates PASS; published with report hash and matching release checksum.
- [x] Add 70 PyTorch questions; CPU-only question validator 70/70, 0 failures.
- [ ] Add actual weather images only after data license/source approval; retrain/evaluate without conflating synthetic metrics.

## Practice / teacher progress
- [x] OpenCV/PyTorch bank integrated: 285 questions total; DB refresh command `python -m app.cli refresh-question-bank` imports without Portal restart.
- [x] Student homepage links Module2/Module3 published courses; teacher-only resource view.
- [ ] Raise 285 to 300 with 15 NLTK questions after worker-group Day21/22.
- [ ] Implement practice modes, tiered hints, independent accuracy, question-version attempts and spaced review statuses (`new/corrected/review_due/review_passed/mastered`).
- [ ] Use UUID primary identity for attempts and student storage; migrate/backup old records first.

## Safety / data protection
- [ ] Admin decision: privatize public repo or approve history rewrite to remove old teacher answers. Do not force-push unilaterally.
- [ ] Admin rotate leaked/default credentials; not done by agent.
- [ ] UUID-based account lifecycle/migration and immediate Hub token/server revocation on disable/delete.
- [ ] Validate Docker network isolation in a separate environment before rollout.
- [ ] Periodic stale spawn / Docker state reconciliation and disk alerting.

## Exams and remaining scope
- [ ] Three 45–60 blank Module1 comprehensive variants (Telco/Bank/E-commerce), plus 60–70 minute controlled tests.
- [ ] Implement first 180-minute `EXAM-STUDENT-A-V1` only after module samples and security controls; currently NOT RUN/NOT IMPLEMENTED.
- [ ] Day21 NLTK + Day22 worker SMS classification, 15 questions.
- [ ] Backup/restore drills, Alembic migrations, exam snapshots/export/manual scoring.

## V0.4 后续（阶段性）
- [x] 学生首页停止重复导入题库；课程详情列出已发布Notebook；独立答题错后不自动泄露答案；Hub阻塞调用转线程并替换Monkey Patch。
- [ ] 课程PPT/PDF上传/预览、教师私有附件访问控制与备份。
- [ ] 基于用户ID的学习进度、任务分配、历史数据迁移、显式提示/查看行为记录与复测队列。
- [ ] 题目分页/难度状态筛选、限时模式及服务端答案访问策略。
- [ ] 98%以外的存储配额、日志轮转、GPU权限实时验证/预约对账；完整503与网络异常回归。
- [ ] Day20、职工组15题、三套强度模拟卷、首套180分钟练习模拟。
- [ ] Playwright及两种分辨率真实截图（需隔离环境可用浏览器）。

## V0.4 本次续做状态
- [x] 课程详情中教师上传PDF/PPTX、公开/教师私有权限区分（卷级Portal隔离）；积分测试覆盖学生403/404。
- [x] 教师布置已发布课程并人工核验完成；学生首页显示实际安排和新系统练习记录，点击不算完成。
- [x] 新系统按User ID记录提示、自学查看和新提交，提供当天/1/3/7天原题复习队列；历史记录标未知。
- [ ] 将附件版本/权限/哈希整合发布manifest，撤回/历史版本/课件备份恢复及真实浏览器PDF预览。
- [ ] 复测改为同知识点变式，教师调整间隔，记录版本/耗时及首次正确率；旧错题页与新复习队列统一。
- [ ] 真正的User UUID迁移（含Hub身份、工作目录、旧答题记录、Token）及完整备份恢复演练。
- [ ] 180分钟练习模拟考试（固定版本、计时、独立目录、保存快照、人工评分、导出）；网络隔离验证前不得称正式考试。

## V0.4 本轮继续
- [x] 原题重复不算掌握；复习队列使用同知识点不同题号变式，服务端检查到期和提示；无变式不自动通过。
- [x] 题单按训练日/知识点/难度筛选与数据库分页；教师统计使用SQL聚合并包含未答题学生、首次/最近/独立答对与提示记录。
- [x] 旧username-only练习记录保留但不向同名重建账号自动显示；同名新账号反馈隔离有HTTP测试。
- [x] PostgreSQL备份实际恢复到网络隔离tmpfs数据库；课件卷实际备份/恢复并校验SHA256。
- [ ] 仍需UUID身份迁移、原学生工作目录隔离、Token吊销；当前练习页隔离不等于Hub/Notebook身份隔离。
- [ ] 考试、作业、教师可调复习间隔/变式策略、题目版本与Alembic、真实浏览器截图仍未完成。

## V0.4 作业提交与模拟考试（本轮）
- [x] 作业存储：Portal独占Docker volume `ai-contest-lab_assignment_files`，按用户ID/作业ID/版本/随机快照ID隔离；快照目录与文件写入后设为只读，重复提交生成新版本而不覆盖旧快照（HTTP测试验证v1在v2之后内容不变）。
- [x] 学生上传`.ipynb`与PNG/JPEG截图，服务端校验扩展名/魔数/Notebook JSON结构、单元格数量、单文件25MiB、单次50MiB、每用户500MiB；Portal不执行、不导入Notebook代码。
- [x] 教师查看/下载快照、人工评分0–100、多次评分保留历史；CSV导出含公式注入前缀防护，教师仅导出自己布置的作业。
- [x] 学生仅访问自己的提交：第二个测试学生访问他人作业页与快照文件均为404（HTTP测试）。
- [x] `practice_exam`模式：固定180分钟、需三模块已发布课程、服务端首次开始写`started_at/deadline_at`；Portal重启后deadline不变且登录会话仍有效（集成测试实测重启）。
- [x] 到期/未开始/已过期交卷均被服务端拒绝（409）；可提前交卷；资源课程版本校验和变化后提交被暂停。
- [ ] 正式/保密考试仍未实现：无每场隔离工作目录、不自动抓取Jupyter最新保存文件、无idle-culler豁免、无考试审计；当前只可称“练习模拟模式”。
- [ ] 提交快照尚无保留策略/自动清理、卷级定时备份（本轮已手工归档`data/backups/assignment_files_*.tar`）、按题号/步骤的结构化评分。
- [x] 教师可多选学生一次布置（≤60人），共享同一课程资源快照但生成独立任务；普通作业支持按北京时间输入、UTC存储的固定截止，过期后服务端拒绝提交。
- [ ] 考试状态看板、超时自动标记（当前只在访问/提交时把`running`改判为`expired`）、超时自动收卷仍未实现。
- [x] 练习历史、复习到期、教师练习统计、教师资源采样与作业/考试页面时间均已接入`local`过滤器（模板不再用`strftime`直显UTC）；新增显示时须继续使用该过滤器。

## V0.4 外部 IDE 连接（本轮）
- [x] 复用JupyterHub原生Token打通VS Code/PyCharm/REST：nginx `/_notebook_auth` + Portal `/internal/notebook-auth` + `ide_auth`规则（本人、账号启用、已改密、IDE开关），Hub仍负责scope/RBAC。
- [x] 不新建账号/表/服务：Token由Hub签发与撤销，Portal不保存明文，只缓存`sha256(Token)`→身份5秒。
- [x] `/hub/api/`纳入网关鉴权：禁用/重置/未改密账号的旧Token最迟5秒失效；Hub不可达fail-closed返503。
- [x] URL Token拒绝（`URL_TOKEN_DENIED`）+ nginx访问日志遮蔽`token=[hidden]`；集成测试断言nginx/Hub/Portal日志无明文。
- [x] Token权限最小化：可读自己、可启停自己容器，不得铸新Token，不得访问他人；管理员Token拒绝（端到端NOT RUN）。
- [x] 学生教程页`/student/connect`与`docs/IDE连接教程.md`；`IDE_ENABLED=0`模拟考试开关（手工验证：Token 403、浏览器不变）。
- [ ] 真实VS Code/PyCharm客户端实测（需装客户端或由学生按教程实测回报）。
- [ ] 教师界面开关（按班级/考试时段开关IDE）与自动化用例；Token使用看板（哪些账号有Token、最近使用时间）。
- [ ] 撤销即时生效（当前≤5秒缓存窗口）与“改密/禁用时同时撤销Hub Token”的联动（需调Hub API，属Token撤销专项）。

## V0.4 界面与静态资源（本轮）
- [x] 挂载 `StaticFiles` 修好 `/static/app.css` 长期 404；样式版本用 mtime 查询串，刷新即更新。
- [x] 只用普通 CSS 重排 19 个模板与 `app.css`（导航分组/表格/表单/pill/统计块/空状态/窄屏），不引框架、不引外部资源。
- [ ] 安装 Playwright+Chromium 后给主要页面建立截图基线，并做 1280/375 两种宽度检查（当前只有 DOM 与冒烟证据）。
- [ ] “我的成绩”页仍是侧栏占位；需与作业评分、练习正确率、课程完成度一起设计后落地。
- [ ] 界面文案与术语统一（如“训练课程/专项练习/模拟考试”在不同页面的措辞、时间列是否都标“北京时间”）。

## V0.5（当前为起步实现，不能宣称达标）
- [x] 基线git/Compose/df/free/nvidia检查；开发前Postgres pg_dump（同机临时0600文件，尚未restore演练）。
- [x] 题库topic知识点注册首版：97 topic，285题全映射，保留原qid；构建器和覆盖报告。
- [ ] 教师审核知识点定义、拆分真正能力目标、核心/职工扩展标签和前置关系；不得把自动topic标签直接用作掌握度。
- [x] 用户提供两本真实学生版PDF及10份Notebook；实际页数/目录已核对，学生材料中心首版开发、隔离HTTP验证并增量部署生产Portal。
- [ ] 教师教材管理台、材料元数据/封面/版本发布、服务端阅读进度和跨设备同步；当前localStorage只记录本浏览器本账号。
- [x] 40个交互实验路由/本地计算已实现，40/40默认参数与控件变更重算Node shim通过，关键算法与真实库对照。
- [ ] 完成所有实验的真实浏览器鼠标操作/兼容性检查与任务书要求的动画/Canvas细节（当前截图仅覆盖重点页面，未逐一真实操作40项）。
- [ ] 至少60个核心点各5级训练与3组确定性变式；当前0个。
- [x] 专项练习采用格式容错匹配：输出忽略空白/标点，检查词元顺序；代码填空优先AST并保留结构/操作符检查。已按用户要求以最小Portal镜像增量部署生产（2026-11-29），生产仅包含此评分补丁，详见部署Smoke/回滚文档。
- [x] Notebook rubric独立使用AST-only表达式比较，与专项练习格式容错文本匹配分离。
- [x] 独立Notebook文件扫描/AST评卷worker、Day01四份rubric、PostgreSQL去重队列/快照、学生评卷页/教师日报与快照下载已在隔离dev实测（Portal不执行代码/无Docker socket）。
- [ ] Notebook实际代码执行与隐藏动态测试的独立沙箱worker、超时/资源限制/中文runtime反馈仍未实现；当前4/132 Notebook仅AST评分。
- [x] 基于账号ID独立证据的掌握度估计服务、学生进度页、教师矩阵/详情页（隔离dev HTTP与Playwright测试，尚未部署）。
- [ ] 教师审核topic定义/样题映射、学情曲线、教师一键针对性布置；看板需纳入最终生产更新。
- [x] Notebook每日学习进度看板首版（北京时间保存/评卷/得分、详情和CSV）开发HTTP验证完成，尚未生产部署；不伪造学习时长。
- [ ] 独立考试工作目录、自动保存状态、幂等到期收卷、Idle Culler保活及教师监控；当前练习模拟不满足。
- [x] Portal子集已在独立Postgres+Portal开发栈验证后增量更新生产（Hub/nginx不重建、DB无迁移）；备份/旧镜像回滚点见`reports/v05/deployment_smoke.md`。
- [x] 独立Full Compose dev栈、Playwright Chromium截图已完成首轮，文件在`reports/v05/screenshots/`。
- [ ] 四人并发尚未覆盖判题/考试/自动收卷；当前部分链路已测。完整验收和其余功能稳定后再更新生产。

## V0.5 Notebook自动评卷/每日进度阶段
- [x] Day01 03/05/06/07：25题、30分AST-only私有rubric，template SHA、stable cell.id/marker、知识点/分值；其余Day01讲解不评分。
- [x] 独立scanner worker：allowlist、只读Home目录、stable file、code hash dedupe、PG queue、不可变快照、force_scan、stale task retry；worker无docker.sock、无学生代码执行。
- [x] 学生`/student/notebooks/`与详情/立即请求；教师`/teacher/daily-progress/`/详情/CSV、教师快照下载。隔离dev实测Hub Contents API save→9/9→8/9→9/9。
- [ ] 扩展剩余128份课程Notebook的rubric，标明不支持项；覆盖Day02–Day19及综合样题。
- [ ] 执行型grader-runner、hidden dynamic tests、时限/CPU/RAM/PID/output边界、类型/图形/torch判题。当前AST只比表达式结构，不能声称业务结果正确。
- [ ] PyCharm客户端真实保存、worker长周期每5分钟实测、服务重启后PG任务恢复/临时快照校验、4学生同时队列积压与错误处理。
- [ ] 完整学生/教师Notebook页面生产发布等待其余功能端到端稳定及DB迁移/回滚评审；生产当前不包含worker与daily-progress。

- [x] 增加可重跑的发布Notebook/评分注册覆盖清点工具，区分AST登记与执行型评分，不将未配置Notebook标为已覆盖。

## V0.6按阶段推进（当前PARTIAL；仅Day00 UNVERIFIED预览已发布）
- [x] 基线安全同步，审核全部manifest列出的132份Notebook结构/空位/代码/API候选；输出逐本审计JSON与课程质量报告。
- [x] 新增只读结构审计器单测；Day01 genfromtxt/NaN/reverse-slice行为在隔离Notebook镜像中抽测；记录Day16->Day20断链。
- [x] Day00 A/B/C、路线/总结、32个pending能力ID、旧ID映射；教师授权后以UNVERIFIED无评分preview增量发布。旧Day01–Day19不覆盖，三份Notebook隔离执行0 errors。
- [ ] Day00逐点教师审核/少量C基础学生试读/正式评分规则和通过条件；preview不记分，完成评审后决定是否升为正式release。
- [ ] 教师逐知识点审定其余课程讲解/函数参数/API prerequisite/实操正确性；逐个知识点做能复现的文教材/样题映射。
- [ ] 完成Day00真实初学者/少量C学生审核、人工独立题评分标准、课程正式版本/质量门、四学生学习与保存测试；未授权不发布。
- [ ] 管理员处理KNOWN_ISSUES #64：审查公开跟踪课程生成器中的填空参考内容是否需要私有化/历史清理；未授权前不rewrite公开Git历史。
- [ ] 建立≥60教师审定function/parameter能力ID及真实先修关系；不把97旧topic或125manifest标签当作完成。
- [ ] Day01 V2（新增release，不覆盖旧件）深度教学、API前置、独立编程、变式及可执行评分；Day16断链由正式Day20课程或改版引用解决。
- [ ] 追加式LearningEvent、全manifest活动采集、教师每日统计正确性/7日30日趋势；没有历史证据不回填。
- [ ] 独立执行型grader/隐藏变式/资源强制限制；四学生真实Jupyter保存并发评分、PyCharm和考试链路。
- [ ] Day02–Day20分阶段V2内容，真实测试答案和变式；完成全部v06报告后再评审生产发布。

## 模块一题目清晰度（进行中）
- [x] 逐本解析published模块一63份Notebook，建立逐题提示inventory；Day05、Day01、Day09已作独立staging修订。
- [x] Day06–Day08参数/限时题部分提示的未发布修订副本，保持代码行为不变。
- [x] Day02–Day04、Day06–Day08题干澄清V2副本，逐项保留代码token、未发布。
- [x] Day09综合V2任务文案、数据泄漏修复和独立编程草稿（未发布/无grader）。
- [x] `staging/v06/module1-autonomy-v2/`建立Day01–Day09九个未发布V2 release，每课新增无代码骨架独立编程Notebook；Day02–Day08追加API示例、参数/返回/错误讲解。任务评分标准/参考解尚未审核，不计质量通过。
- [ ] 对63份Notebook逐题审校任务目标、输入输出、分类边界和先修API；避免将结构清点等同于完整审计。
- [ ] 完成Day05其他练习、Day01–Day09逐点讲解和练习，教师审核及参考答案运行；按版本化方式发布，不覆盖已有学生文件。

## 官方样题专项对齐（staging，PARTIAL）
- [x] 以学生组/职工组任务书PDF作为直接考点来源，登记页数/SHA；学生组Module1识别13步、53编号空位并逐个链接到官方样题Notebook cell/source line。
- [x] 枚举当前220本published Notebook和285道题库题，为每个Notebook cell/题库题记录必考/高频/必要基础/变式/扩展评级、证据与point refs；用户明确审核批准并通过v0.7.1 Portal发布。
- [x] Day19严格接口V2：`predict_image(image_path, model)`只返回类别索引；logit不称confidence。
- [x] Matplotlib/Seaborn/OpenCV PNG MIME及本地JupyterLab浏览器显示通过；11个inline backend overlay已作为独立V2发布，覆盖65处Agg硬编码，旧release不覆盖。
- [x] Day09官方步骤复刻与无泄漏工程实践分开；Day01核心/拓展分层、Day05 40题、Day06/07 18题、Day19精确接口V2均已版本化发布。训练Notebook无自动评分，release quality gate保持UNVERIFIED。
- [x] 职工组选手worker role、角色隔离课程与Hub Seeder过滤已在v0.7.3生产部署；三个课程已发布，详情见`reports/v073/production_release.md`。
- [ ] 创建首个职工组选手后验收真实Hub登录/首次改密/工作目录/add-only下发；当前尚无真实worker账号。
- [ ] 完成职工组逐空教师审核、参考解/等价答案/grader和变式覆盖；worker专属在线题库仍为空，映射仍PARTIAL。
- [ ] Day06/Day07直接考点题库、Day09至少三套完整综合变式、OpenCV/PyTorch官方参数训练、职工组NLTK/分类训练。
- [ ] Day05/Day06/Day07 40/18题参考答案、等价/错误答案验证及网页Bank逐题接入；当前无答案键/无自动评分。
- [ ] 四学生并发与真实JupyterHub浏览器图表验收；正式课程质量门/明确授权之前不部署。
- [x] Day06图表显示入口修复随v0.7.3 Portal部署（主页优先inline V2、旧版迁移提示），未覆盖现有学生Notebook。
- [x] 职工组模块一图表课发布独立inline V2；学生组/职工组模块一V2 inline已成为课程目录当前版本，旧release保留但撤下显示；Seeder add-only补发，不覆盖个人文件。
- [ ] 由职工组选手确认其JupyterLab浏览器里图像节点实际显示；浏览器现场验证仍NOT RUN。
- [x] Module1当前发布的Day06/Day09 inline Notebook已修复`plt.show()`之后的绘图/保存断言顺序；V3替代V2目录，旧文件保留。静态测试覆盖所有当前published Module1 Notebook。
- [ ] 真实学生浏览器逐账号确认图片显示；历史V1/V2个人副本仍保留，打开历史副本仍按旧代码行为。
- [x] Notebook课程链接404修复：Portal v0.7.5通过`/hub/spawn?next=`启动server后打开文件。
- [ ] 真实职工浏览器完成Hub spawn→V2 Notebook文件打开端到端验证。
- [x] stu03空白Notebook线程耗尽有临时缓解和v0.7.6新spawn线程池限制；未强制重启用户server。
- [ ] stu03刷新确认页面恢复；保存后自行重启Notebook，以确认新线程限制在该用户server生效。
- [x] stu03空白页定位为pids/thread耗尽；stu03现有server临时增至768 PIDs以恢复API，v0.7.6 Hub将新Notebook的BLAS/OpenMP线程池限制为1。
- [ ] stu03保存工作后自行重启Notebook，使新线程限制生效；确认JupyterLab页面不再空白。
- [x] v0.7.8 Portal logout通过Hub内部stop-self endpoint停止当前账号Notebook，退出前提示保存；不删除个人文件。
- [ ] 实际用户切换账号确认logout停止旧server且新账号spawn成功（生产Hub认证stop E2E未运行）。
- [x] 职工组ZIP三模块Notebook已做JupyterHub相对路径适配并作为3个worker课程bundle发布；答案速查/预存outputs留在学生目录之外。

- [ ] 公网练习包上传首次超时后，另行验证公网链路的稳定性和大包实际吞吐；现阶段大包使用局域网。

- [x] 教师可删除练习包；新包使用填写的名称作为工作目录，旧副本不覆盖。

- [ ] 请报告问题的 stu03 从门户工作台重开工作目录，确认实际浏览器恢复。
