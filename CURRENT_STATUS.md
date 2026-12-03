# Current Status — V0.3 work in progress

Last observed: 2026-11-28. V0.3 baseline HEAD: `78b5d6fbccbf69c7870d51ab7b1cdd20e5d1a359`. This document supersedes older contradictory status paragraphs; evidence is in `reports/v03/`, `reports/v04/` and `TEST_REPORT.md`.

## Platform

| Component | Current state | Evidence / caveat |
|---|---|---|
| Docker Compose stack (nginx, Portal, PostgreSQL, JupyterHub) | Running; JH/Portal/Postgres healthy | `docker compose ps` |
| LAN | `http://172.22.22.131/healthz` returned 200 | Health endpoint only, not full browser session |
| Public | `https://858144.xyz/healthz` returned 200 | Health endpoint only |
| Existing Notebook | Active student server(s) left running | No current student containers were stopped by this work |
| JupyterHub health | `/hub/health` Docker healthcheck enabled | Container healthy after latest rebuild |
| New Notebook admission | 正常：临界值98%，另有最低5GiB可用空间门槛 | 本轮根盘`df`显示38%；环境使用量会变化，需持续监控 |
| Student session data | Existing student work dirs not migrated or deleted | No UUID/identity migration performed |

## Host resources (current snapshot)

- Root volume: 本轮`df -h /`显示457G总量、165G已用、270G可用（38%）。先前96%为历史快照；空间变化非本轮清理操作造成。仍不要prune或删除未知数据。
- Memory: about 60GB MemAvailable; host memory threshold is not currently the bottleneck.
- RTX 3080: latest `nvidia-smi` snapshot shows ~11.9GiB used at 100% utilization by another host project (`/home/wubin/Strata/engine/strata`); only ~16MiB free. A disposable GPU telemetry probe still returns model/VRAM/utilization/temperature, so GPU-allowed students are intentionally downgraded to `cpu-fallback` (see KNOWN_ISSUES #45). No other project's process was stopped.
- Docker build cache ~13GB; not assumed safe to delete. Old images/other projects were not removed.
- Migration plan exists at `docs/disk_migration_plan.md`; no migration executed.

## Teaching delivery

| Resource | State |
|---|---|
| Module 1 Day01–Day09 | Previously published and reported PASS; not all re-run in this V0.3 turn |
| Module 3 Day10–Day13 OpenCV | Published; each course full gate report 9/9 PASS |
| Module 2 Day14–Day19 PyTorch | Published; each course full gate report 9/9 PASS, CPU-compatible |
| Student-group Module 2 sample `sample-student-m2-v1` | Published; synthetic four-class dataset, full CNN notebook, actual CUDA training, state_dict save/load and CPU clean-kernel run verified |
| Online practice bank | 285 questions loaded: NumPy25/Pandas80/Matplotlib20/Seaborn20/sklearn20/OpenCV50/PyTorch70; full image execution 0 failures |
| Module 3 existing sample | Original 8-blank sample remains; Day13 adds a separate end-to-end synthetic template-matching project |
| 300-question target | 285/300. Worker NLTK 15 not started |
| Complete exam | Not implemented; no formal exam security claim |

## Stability, admission, and regression

- During startup a new user server can briefly return proxy 503 while the Jupyter Server port is not ready. Nginx now returns a Chinese retry page for `/user/` 502/503/504. JH healthcheck is enabled. Historical logs also contain a 120s API readiness timeout that could not be reproduced in the most recent successful 40-test run; this remains PARTIAL, not declared fully fixed.
- `tests.integration.test_course_day` (6) passed after making the login-delivery assertion tolerate the documented startup 503 page. The new server readiness path is separately polled by the spawn helper.
- One mixed integration run: 40 tests PASS before the host disk entered critical state. A later `test_unified_env` run was refused by resource admission when available root space measured 95.38% critical; no GPU fault was implicated.
- Resource gate denies **new** CPU/GPU notebook starts at 98% disk usage or below the configured minimum memory. Existing servers are not killed. After the threshold change, an isolated CPU→GPU mode-switch and file-persistence test passed.
- Seeder descriptor leak regression is retained; Hub fd count stayed low in sampled runs.

## Unresolved admin/security items

- GitHub repository is still public and teacher answers remain in Git history. `teacher_resources/` is ignored for new commits, but no history rewrite/repo privatization was performed.
- Credential rotation is still an administrator action; no real student credentials were changed.
- Username-based historical identity remains; UUID migration not started.
- Hub API token/active server revocation on account disable, strict container network partitioning, exams, NLTK, and spaced-repetition learning state are not complete.

## V0.4 本次继续（当前）
- 复习到期后实际使用同知识点的不同题目，原题重复答对不推进；当天/1/3/7天复测，提示后不算独立。无变式题时不标掌握。
- 练习页数据库分页，教师统计包括未答题学生，并区分提交数、题目数、首次正确、最近正确、独立答对和提示数。旧用户名历史保留但不自动归属到同名新账号。
- Portal PostgreSQL与课件专用卷已分别实际备份并在隔离环境恢复核对；两份备份不是跨介质原子快照。详见`reports/v04/review_progress_restore.md`。
- 同名账号旧练习反馈隔离已测，但Notebook工作目录/Hub仍按用户名；UUID迁移、Token撤销、网络隔离与考试仍未完成。

## V0.4 续做（上一阶段）
- 已在新增表前备份Portal PostgreSQL并通过`pg_restore --list`检查（尚未做隔离恢复演练）。新增课件独立存储、教师任务安排、新提示事件和复习队列；旧历史仍保留。
- 课件上传支持学生公开/教师专用PDF和PPTX；文件不进入Notebook容器或公开Git。教师可布置课程并在核验后标记完成，学生首页显示新系统安排与新提交数据。
- 新练习提示/答案查看按User ID记录，复习按当天、1、3、7天计算；历史提示不可知不伪造。当前复习仍是原题，不支持变式/教师调整。
- 账号UUID/Notebook路径迁移、Hub令牌撤销、网络隔离、考试与作业尚未完成。详见`reports/v04/continuation.md`。

## V0.4 阶段性交付
- 学生页使用本地浅色布局与导航；`/courses/`和`/courses/<release_id>`列出已发布课程和各Notebook。PPT/PDF上传、真实课程进度尚未实现。
- 学生首页不再调用题库导入，仅读取数据库题目数量；错误提交后不再自动显示答案，自学按钮需明确POST。答题反馈来自数据库而非URL。提示行为及独立正确率尚未记录。
- Hub资源探针、Docker状态采样、课程下发移出异步事件循环，使用自定义Spawner代替全局Monkey Patch；保留98%临界值并新增5GiB绝对可用空间门槛。
- 实测资源/下发单元23项PASS、练习与GPU切换集成11项PASS；完整需求及浏览器截图尚未验收，见`reports/v04/acceptance_matrix.md`。

## V0.4 作业提交与模拟考试（本轮）
- 新增作业/考试四张表前已`pg_dump -Fc`备份，并在`--network none`临时tmpfs PostgreSQL中真实`pg_restore --exit-on-error`恢复核对（users=12、questions=285、v04表=7）。旧表与学生目录未迁移、未删除。
- 学生可上传`.ipynb`+PNG/JPEG截图；Portal不执行学生代码。快照存Portal独占volume `ai-contest-lab_assignment_files`（不在Notebook容器、不在Git），快照目录只读、文件带SHA256清单，重复提交生成新版本不覆盖旧快照。
- 教师可布置、下载快照、人工评分0–100（保留多次评分）与导出CSV（公式注入前缀防护）；学生只见自己的提交，第二个学生访问他人作业/文件404。
- `practice_exam`模式固定180分钟且需三模块已发布课程；deadline由服务端写入并在Portal重启后保持不变，未开始/过期提交409。当前标注为“练习模拟模式”，正式保密考试（隔离工作目录、自动抓取最新Notebook、idle-culler豁免、审计）仍未实现。
- 测试：unit 34项PASS（含新增`test_submissions`4项、`test_timeutil`4项）；集成43项PASS（`test_phase1`/`test_session_security`/`test_course_day`/`test_practice`/`test_course_materials`）；`test_unified_env` 7项中3项FAIL，原因是宿主GPU被其他项目占满，平台按设计CPU降级（KNOWN_ISSUES #45）。详见`reports/v04/homework_exam.md`。

## V0.4 作业批量布置与截止计时（本轮）
- 教师可一次为多名学生（≤60）布置同一课程任务；普通作业支持按北京时间输入的固定截止（存UTC），过期后服务端拒绝提交并在页面隐藏提交入口；练习模拟考试拒绝固定截止，只用“开始后180分钟”。
- 时间显示统一通过`local`过滤器按Asia/Shanghai（可用`TEACHING_TIMEZONE`覆盖）渲染，数据库仍存UTC；仅作业/考试页面与考试CSV已接入，其他页面仍显示UTC原始值（已记入TODO）。
- CSV导出列：任务/类型/学生账号/截止/提交版本/提交时间/分数/评语（均北京时间显示，UTC存储）。
- `local`/`local_from_epoch`过滤器已覆盖练习历史、复习到期、教师练习统计、教师资源采样时间与作业/考试页面；判定仍按服务端UTC，显示只是换算。
- 测试：unit 34项PASS、集成43项PASS（含新增批量布置与截止计时用例）。详见`reports/v04/homework_exam.md`。

## V0.4 外部 IDE 连接（本轮，已上线到本机部署）
- Portal（新镜像）、nginx（新模板）、Hub（含资源快照线程安全修复）均已重建并`healthy`；`IDE_ENABLED`默认`1`。
- 学生可用：`/student/connect`教程页 + JupyterHub `/hub/token`自助生成/撤销 + VS Code/PyCharm/curl地址说明；实测本人Token读写自己服务器、kernel WebSocket、启停自己的容器均通过。
- 安全语义变化：`/hub/api/`不再“有Token/Cookie即可用”，必须经Portal规则（账号启用、已改密、允许IDE、本人）；URL Token拒绝且日志遮蔽`token=`；管理员Token拒绝；Hub不可达fail-closed。
- 未验证：真实VS Code/PyCharm客户端NOT RUN；`ADMIN_TOKEN`端到端NOT RUN；`IDE_ENABLED=0`只有手工验证。证据与矩阵见`reports/v04/ide_token.md`，教程见`docs/IDE连接教程.md`。

## V0.5阶段状态（2026-11-29：生产已增量上线专项练习格式容错判分；其余新功能未部署）
- 起始基线HEAD `de6b9af0ac38eae1137617154281fde79e6ef986`；生产Portal当前Image ID `sha256:b8a5b5b34c05413ea14bf825b7028a161c87ea557fdb7f298484b3d05e94a205`，基于旧生产`d3f452c`叠加Practice评分补丁。2026-11-30另增量发布Day00无评分UNVERIFIED课程preview（manifest23/135），未重建Portal。当前容器不含Notebook grader/日报/40实验/Mastery等dev新功能；回滚见`reports/v05/deployment_smoke.md`和`reports/v06/deployment_smoke.md`。
- 知识注册：97个现有题库topic稳定ID，285/285题映射，历史qid不变；真实教材章节已关联，未推断学生掌握度。
- 学生教材目录/阅读：真实60页与123页学生PDF、页码目录和10个Notebook现已部署；入口`/materials/`，reader/file/notebook子路由。进度/收藏存当前浏览器且按用户ID隔开。教师答案PDF未提交。
- 生产交互课堂目前有已部署的8个NumPy实验；开发分支已扩成40个实验路由/本地计算，待完整验收后再更新生产。
- 本次评分补丁部署前另做PostgreSQL备份`data/backups/portal_pre_practice_tolerant_20261129T162507Z.dump`（0600、117936字节、SHA见deployment报告）；无DB迁移。旧Portal镜像回滚tag `ai-contest-portal:rollback-practice-20261129T162507Z`；仅重建Portal，Hub/nginx/Postgres未重启，`nb-stu03`仍运行。
- 部署后Portal healthy；本机/公网healthz均200；生产管理员只读材料/实验smoke及当前Portal `grade()`容错空格/标点/AST测试通过，未做视觉截图。
- 11:03主机复测：RTX3080仅1MiB占用，无GPU进程；MemAvailable约57GiB。四名临时学生隔离全栈Notebook/练习并发片段已PASS，判题/考试负载仍NOT RUN。
- 验证：host unit 119（114 PASS、5 SQL worker测试因宿主缺SQLAlchemy SKIP）；相同5项在Portal依赖镜像中PASS。Notebook离线10/10无error，Playwright截图13张，四人登录/Notebook/练习并发片段PASS；AST Day01 worker 9/9→改错8/9→改回9/9；执行判题与考试全链路NOT RUN。
- 最新开发分支其余功能（尚未部署）：40个图解实验路由/本地计算、mastery学生/教师页面及Notebook AST worker；practice容错评分补丁已单独增量部署。Playwright Chromium截图13张，四人隔离全栈Notebook/练习/Contents和Jupyter存档链路部分通过；host unit 119（114 PASS、5 SQL worker项SKIP），镜像worker测试5 PASS。详见`reports/v05/`。
- 专项练习判分格式容错已部署生产：输出题忽略空格/标点并保持词元顺序，blank代码题用独立AST格式等价比较并保留操作符语义。
- 开发分支`/practice`同样使用格式容错判分；生产只部署该判分补丁，开发分支其余未完成功能仍未部署。
- Notebook grading首批Day01 4/132本（25题/30分）在隔离dev以AST-only评分；Jupyter Contents API实际保存后分数9/9→8/9→9/9，评分按knowledge_id关联Mastery实训栏但不计独立掌握。四学生同时保存并各自得到9/9（worker串行处理）。日报按北京时间mtime/评分汇总，不估算专注时间；新worker/日报页未部署生产。
- 生产保留教材中心+NumPy前8实验与专项练习容错评分补丁；本轮40实验/Mastery/Notebook评卷代码仍未部署。
- **V0.5仍未达标**：60点×5级×3变式、Notebook执行型判题（当前只AST）、PyCharm保存、教师一键专项布置、考试独立目录/自动收卷/Idle Culler、四人判题/考试全链路仍未完成；生产新worker未部署。截图未覆盖所有40操作/跨浏览器。详见`reports/v05/acceptance_matrix.md`。

## V0.4 界面排版与静态资源（本轮，已上线到本机部署）
- 样式现在真的被送达浏览器：`/static/app.css` 由 Portal `StaticFiles` 挂载提供（200，9305 字节，链接带 `?v=<mtime>`）。此前该路径一直 404，等于所有页面都是无样式纯文字。
- 学生端与教师端 19 个模板统一重排（侧栏导航分组 + 当前项高亮、表格有表头与状态 pill、按钮化的主操作、空状态、筛选条、统计块），业务文案与语义未改；Portal 仍不执行学生代码，无新增 JS 框架、无外部资源。
- 验证：unit 54、集成 77 全 PASS；`tools/ui_smoke.py` 逐页 200。浏览器截图/窄屏 NOT RUN（KNOWN_ISSUES #55）；`test_unified_env` 未重跑（#45）。

## V0.6首轮（2026-11-30，Day00有限试运行已部署，其余功能仍开发中）
- 启动前按要求确认工作树干净、`git fetch`、`git pull --ff-only`；基线`711b38506feda4fa90f881392c40d58bf638e626`。
- 新增只读课程审计器，逐本解析manifest全部132份Notebook：22 releases（19天课+3样题）、0缺失；输出`reports/v06/curriculum_audit.md`与逐本JSON。审计结论为PARTIAL：结构统计齐全，教师逐知识点审校/隐藏答案语义复核仍继续。
- Day00 A/B/C在教师明确要求后以UNVERIFIED无评分试运行发布到`curriculum/releases/day00-python-foundations-v3`；生产manifest现23个published release/135个Notebook（另保留published=false的V2记录）。V2已撤回，root release/任何潜在学生副本不删除；V3 source/32个pending审核能力ID在`staging/v06/`，新登录add-only发放。本轮没有批量触碰真实学生Home。
- 测试：最新host完整unit 149（144 PASS、5 SQLAlchemy worker测试host缺依赖SKIP）；审计+Day00生成器与模块一staging生成器回归PASS；三份Day00 Notebook在无网络、1CPU/1GiB镜像执行均0 error。生产课程列表/详情HTTP与临时目录Seeder幂等、不覆盖测试PASS；Playwright/四人运行/自动评分未测，Day00无grader。
- 实际课程缺口：Day01旧实训用`genfromtxt/delimiter/skip_header/nan_to_num/[::-1]`但旧讲解未教；Day16引用manifest不存在的Day20；Day01–Day19旧版19份“独立实训”仍有代码骨架。Day00 V3有3个未评分空白练习；新增Day01–Day09无骨架独立任务只在staging，尚无人工rubric或自动评分。
- 模块一V2合并草稿位于`staging/v06/module1-autonomy-v2/`：Day01–Day09九个release都增加无骨架`09_独立编程.ipynb`；Day02–08扩充API教学示例/边界/错误说明，Day01/05增加知识点，Day09修正标签/标准化泄漏并澄清59处旧裸提示。九份课的讲解和独立任务空白Notebook镜像smoke均0 errors；Day09限时题临时参考填法断言通过。以上只验证演示/空白Notebook，不代表独立任务解法或rubric通过，manifest均published=false。
- 逐题prompt inventory记录331个填空位、115处启发式flag（其中76处同代码行无文字提示，包含PDF另有任务说明的样题空位）；需逐题人工确认，不能当作已证实缺陷。修订只在V2 staging。
- 官方专项对齐首轮：学生/职工原始任务书页数及SHA已记录，学生组Module1 53个官方空位已链接样题源cell；当前published 220本Notebook的1,642个cell及285道题库题有v0.7.1评级，Portal课程详情展示Notebook与cell评级，练习页显示题级评级/官方点链接。职工组独有题库仍空，覆盖仍PARTIAL。Day19新V2已按官方两参数/索引返回修复；Day09分开官方顺序复刻和正确无泄漏流程；Day05有40道未评分题草稿，Day06/07有18道官方图表参数空白练习草稿。
- V0.7.1官方样题对齐已生产发布：Portal首页版本号、评级筛选/官方53点链接，以及15个add-only V2 release；manifest 38 published/220 notebooks。Portal image `sha256:b9d24b0f59543e74275abefd3dfbf0e008e644e0fba75c39b1f90a18bb3c5921`健康，后续v0.7.2升级记录见`reports/v072/question_order_release.md`。
- published旧学生Notebook共审计65处Agg强制backend，11个inline V2新release覆盖命中，旧release保留；Matplotlib/Seaborn/OpenCV本地JupyterLab浏览器三图显示PASS。新release add-only下发，未批量改学生Home；真实四学生并发NOT RUN。
- V0.7.2专项练习默认顺序改为Module1→Module3→Module2、日内按bank.json顺序，默认评级切为学生组必要基础；`/practice/next`使用相同课程顺序。Portal image `sha256:1135a4e9e564267e4e05787dcf736294853e4e01390cf1b5c6e3d50341a7a8bb` healthy；临时Portal/Postgres排序与筛选integration PASS。
- V0.7.3已发布职工组选手账号及三门课程；v0.7.4按要求将学生/职工Module1 inline V2设为当前目录版本，学生旧release仅从manifest撤下，个人文件不覆盖/删除。53个官方点跳转改到V2样题；7个活跃学生账号已add-only补发inline课程。manifest 36 published；Portal v0.7.4 healthy，仅Portal更新，Hub/Notebook未重启。MIME/HTTP/单测PASS；实际学生浏览器图像节点NOT RUN。详见`reports/v074/module1_inline_replacement.md`。
- V0.7.5修复Notebook直链404：课程及Notebook进度文件链接改经`/hub/spawn?next=/user/...`，确保个人server停止时先启动再打开Notebook。worker V2文件在工作目录且可读；Portal v0.7.5 healthy，仅Portal更新。隔离HTTP链接验证PASS，真实worker浏览器spawn E2E NOT RUN，详见`reports/v075/notebook_404_fix.md`。
- V0.7.6修复Module1当前Day06/Day09 inline Notebook `plt.show()`后的axes/图文件断言顺序；V2从课程目录撤下、V3 add-only发布，旧release与个人文件保留。Day06全门PASS、Day09工程讲解10 PNG/0 errors，unit 162（157 PASS、5 SKIP），36 published。7个活跃学生账号Seeder检查14项均up-to-date。Portal v0.7.5健康；真实浏览器图像确认NOT RUN，报告`reports/v076/plt_show_assert_order.md`。
- stu03空白Notebook由Jupyter Server线程耗尽导致：`/api/contents` 500 `can't start new thread`，pids.current=513/limit=512。未重启stu03，临时limit升至768后API status/contents返回200。v0.7.6 Hub为新Notebook设置BLAS/OpenMP线程池上限1，PIDs默认512；stu03保存后需自行重启应用新环境。真实浏览器确认NOT RUN，详见`reports/v076/stu03_blank_notebook.md`。
- 未完成：≥60教师审核函数/参数级知识点、Day01–20 V2全量增量发布、执行型判题worker、追加式全学习事件、教师完整每日计划/历史/曲线、复习变式、四学生V0.6评分/自动收卷。Day00只作UNVERIFIED无评分预览，32 IDs逐点审核仍pending。审计发现公开旧生成器含填空参考内容（KNOWN_ISSUES #64），待管理员决策历史清理；没有向V0.6新生成器加入隐藏答案。
- 2026-11-30学生点击“实验环境”404已定位并修复：链接此前错误带`/hub/user/`，改为JupyterHub正确的`/user/` user-server路由。仅最小Portal overlay更新，Hub/nginx/Postgres不变；当前Portal image `sha256:57a89948e83eba53c7e9efc8824fb3d10b121091a56e9bcfb512bd8d4a28182e` healthy。生产course/student-connect HTTP smoke及`/user/`API200/WebSocket101观察通过；未代表报告问题学生启动Notebook。
- V0.7.7 Portal logout会使用当前账号Hub cookie/XSRF停止本人Notebook server后清Portal/Hub cookies，并提示先保存工作；不删除个人文件。Portal healthy，仅Portal重建；真实生产Hub API停服端到端验证NOT RUN，未停止现有用户server。见`reports/v077/logout_stop_server.md`。
- V0.7.8取代v0.7.7的logout尝试：Portal logout改调Hub内部最小权限stop-self路由，以签名session用户名和共享内部token停止本人server，Hub校验授权。Portal/Hub healthy，无DB迁移，未主动停止现有server。候选fake-Hub测试PASS；生产真实授权停服E2E NOT RUN。见`reports/v078/logout_stop_server.md`。
- V0.7.9已将用户提供的职工组ZIP三份Notebook导入模块一/二/三bundle，统一为JupyterHub相对路径；去掉预存输出，inline运行，reference answer速查不进入学生目录。36 published；当前worker Home Seeder显示3项up-to-date。Notebook镜像19/24/20 cells 0 errors；真实浏览器/评分审核NOT RUN。见`reports/v079/worker_zip_import.md`。

- 教师账号后台可发布/删除 ZIP（512 MiB上限），按选定组别add-only解压到填写名称目录；同名已有个人目录不合并。隔离320 MiB上传/分组/删除测试PASS；生产实际包已发布，收到的用户副本删除不影响。公网大包上传NOT RUN，大包建议局域网。
