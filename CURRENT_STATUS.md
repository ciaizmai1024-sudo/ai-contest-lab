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

## V0.5 开发状态（2026-11-29，本轮完成基线、注册表及首批交互实验；未部署）
- 基线HEAD `de6b9af0ac38eae1137617154281fde79e6ef986` 与 origin/master 一致；工作从干净树开始。数据库已生成0600的自定义dump到 `/tmp/ai-contest-v05-preflight.dump`，未做restore演练。
- 新增 `curriculum/knowledge/registry.json`、题库topic覆盖工具与只读service：97个source-topic知识点ID，285/285题关联，Question ID/答题历史未变。映射不等于已审核课程能力；先修/页码/实验/样题引用都留空。
- 用户新增`references/`真实学生教材PDF和10份配套Notebook；导入学生版到`curriculum/materials/`（教师答案PDF保持ignore/不入Git/dev容器），建立60页/123页真实物理页码目录。
- 新增登录后`/materials/`基本目录、原生PDF阅读/下载、页码跳转、本浏览器本账号阅读位置/收藏、10份Notebook下载；隔离Portal HTTP实测PASS，生产未部署。
- 新增登录后 `/visual-lab/` 和8个浏览器本地NumPy互动实验（shape、切片、axis、reshape、NaN、布尔筛选、argsort、CSV）；生产未部署，HTTP/真实浏览器未验收。
- 验证：registry 6项、materials 5项、纯JS算法8项；全unit 73 PASS；Jinja 22模板解析PASS；JS/py_compile PASS。Notebook镜像NumPy 2.2.6对照7类数值操作PASS；10本教材Notebook离线执行0 error outputs；隔离Portal HTTP材料集成PASS。旧V0.4集成测试本轮未重跑。
- GPU已按用户通知释放；09:11 `nvidia-smi`确认RTX3080只占1MiB。宿主RAM可用约6GiB。
- **V0.5大部分目标尚未实现**：教师教材管理/跨设备阅读进度、其余32个互动实验、60知识点五级训练、隔离执行判题、掌握看板、独立考试目录/自动收卷、真实浏览器及4人并发均未完成。生产栈未热更新。详见 `reports/v05/`。

## V0.4 界面排版与静态资源（本轮，已上线到本机部署）
- 样式现在真的被送达浏览器：`/static/app.css` 由 Portal `StaticFiles` 挂载提供（200，9305 字节，链接带 `?v=<mtime>`）。此前该路径一直 404，等于所有页面都是无样式纯文字。
- 学生端与教师端 19 个模板统一重排（侧栏导航分组 + 当前项高亮、表格有表头与状态 pill、按钮化的主操作、空状态、筛选条、统计块），业务文案与语义未改；Portal 仍不执行学生代码，无新增 JS 框架、无外部资源。
- 验证：unit 54、集成 77 全 PASS；`tools/ui_smoke.py` 逐页 200。浏览器截图/窄屏 NOT RUN（KNOWN_ISSUES #55）；`test_unified_env` 未重跑（#45）。
