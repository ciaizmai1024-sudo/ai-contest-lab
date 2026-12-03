# 进度

## 会话 1 (Phase 0)
- 主机探测、两份样题 PDF 全文分析 (docs/sample_analysis_*.md, sample_comparison.md, knowledge_mapping.md)。

## 会话 2 (授权安装 + Phase 1)
- 管理员授权 (sudo.txt) 安装 Docker 29.10.1、Compose v5.8.1、NVIDIA Container Toolkit; 用户加入 docker 组。GPU 容器可访问 RTX 3080 已验证。
- Phase 1 完成核心闭环: 门户(FastAPI)+ JupyterHub(DockerSpawner)+ PostgreSQL + Nginx; 学生独立 CPU Notebook; 隔离、资源限制、持久化均由测试验证 (13 项 OK)。
- 部署方式: `scripts/install.sh` (已执行, 幂等)。入口见 reports/phase1/status.txt。
- 注意: `docker compose` 需要 docker 组, 新登录会话后自动生效。

## 下一步
1. Phase 2: GPU 镜像 (PyTorch CUDA)、GPU 准入/排队、空闲回收、容器状态对账。
2. Phase 3: 样题 Notebook 生成与自动验证。
3. 磁盘: 仅剩 ~24G, GPU 镜像前需确认空间。

## 会话 3
- 入门 Notebook (curriculum/welcome, 首次启动自动复制) 已完成并通过测试。
- 测试账号改为 itest_a/itest_b (不再触碰真实学生 stutest_a)。
- GPU 版 PyTorch 镜像 ai-contest-notebook-gpu:dev 已构建并在 RTX 3080 上验证 (torch 2.14.1+cu130)。
- **磁盘警告**: 根分区 98% 已用, 剩余约 8.9G。GPU 镜像 10.1G。需要管理员扩容或迁移 Docker 数据目录后再继续 (CPU 依赖补齐、样题 Notebook 都需要空间)。
- 尚未做: CPU 镜像补 OpenCV/NLTK/数据 (已暂停, 等待磁盘决策); 样题 Notebook。

## 会话 4 (统一 Notebook 架构)
- 只保留 ai-contest-notebook:stable 一个学生镜像; CPU/GPU 为启动时选择。
- 新增: GPU 准入 (上限4, 超限回退 CPU), GPU 权限 (教师开关 + CLI), idle culler, 欢迎页设备显示, 统一环境测试 (7 项) 与 CPU/GPU 环境检查脚本。
- 修复: 缺少 JUPYTERHUB_CRYPT_KEY 导致 Hub 崩溃循环 (已写入 .env 并由 install.sh 生成)。
- 测试: test_phase1 14 项 + test_unified_env 7 项 + 单元测试 5 项 通过。
- 未做: 样题/课程/题库/考试 (按指令优先级, 尚未开始); 并发压测; 显存监控页。

## 账号重置 (操作记录)
- 备份: data/backups/portal_before_purge_20261128_115051.sql (删除前完整数据库转储, 含全部账号)
- 删除门户全部 23 个账号 (含 admin、教师账号、测试账号、stutest_a/stutest_b), 审计日志保留 (action=purge_all_users)。
- 删除前已通过 Hub API 停止这些账号的运行中 Notebook (0 个剩余)。
- 学生工作目录 data/users/* 未删除 (数据不属于账号记录)。
- 历史账号恢复记录：曾创建两个学生测试账号并使用默认口令；用户名/口令细节从当前文档移除。该口令曾进入公开Git历史，必须由管理员轮换（见docs/SECURITY.md）。
- **当前没有教师或管理员账号**。需要创建后才能在网页端管理学生。

## admin 恢复与账号管理 (操作记录)
- admin 从删除前备份恢复 (同一行、同一密码哈希)。备份显示 admin 的哈希与初始文件不符 (删除前已改过密码), 因此原密码无法恢复。
- 已为 admin 生成新随机密码, 保存在 data/secrets/initial_admin.txt (权限600), 首次登录须修改。
- 账号管理页面 (/teacher/) 已改为: admin 可以创建/修改学生、教师、管理员账号, 可以设置用户名、初始密码、角色、GPU 权限、启用状态; 教师只能管理学生账号。
- 新增 CLI: delete-user (拒绝删除最后一个启用中的管理员)。

## VPS 858144.xyz 释放 443 端口 (操作记录)
- 原状态: nginx 443 由 /etc/nginx/sites-available/858144.xyz 的 server 块反向代理到 127.0.0.1:30141 (pi-web.service, Pi Web v0.18.0)。30141 仅被该站点引用。
- 操作: 备份 /root/backup-443-20261128_040540 (完整 /etc/nginx、pi-web.service unit、原站点文件); systemctl stop pi-web.service; 去掉 443 server 块 (保留 80 块); nginx -t 通过后 reload。
- 结果: 443 与 30141 不再监听; pi-web.service 为 inactive (仍为 enabled, 重启后会自动启动); 3000、8787、8443、30140 正常; 11434 的 502 为原有状态 (frp 18003 后端未连接)。
- 回滚: 将备份中的 nginx 目录与 pi-web.service 复制回原位, 执行 systemctl start pi-web.service 与 nginx -t && systemctl reload nginx。
- 副作用: 80 端口的 301 跳转指向 https://858144.xyz, 但 443 已关闭, 访问 http 会失败, 需要按新的443服务重新配置。

## 公网访问 https://858144.xyz (方式: frp tcp 隧道 + VPS nginx 443)
- 本机 ~/frpc-llama.toml 新增代理 ai-contest-lab: 127.0.0.1:80 -> 858144.xyz:18006 (已 frpc reload, 其它隧道未受影响)。frpc 配置含令牌, 不在仓库内。
- VPS: /etc/nginx/sites-available/858144.xyz 恢复 443 块, 反代 127.0.0.1:18006, X-Forwarded-Proto https。备份: /root/858144.xyz.before-platform.<时间戳>。
- 本地 nginx 模板新增 absolute_redirect off, 使跳转保持 https 公网地址与局域网 http 地址。
- 验证: https://858144.xyz/healthz 200; http 301 到 https; 测试学生门户登录后 /hub/ 自动进入其个人Notebook (SSO 在公网 https 下通过)。
- 注意: COOKIE_SECURE 仍为 0 (局域网 http 仍需可登录); 公网访问 cookie 未加 Secure 标记。

## 课程下发修复 (学生看不到 Day01/Day02)
- 原因: 资源下发只在 Notebook 启动 (pre_spawn) 时执行。Day01/Day02 发布前已启动的学生服务器不会再次执行, 学生目录里没有课程。
- 修复: 下发逻辑移到 hub/services/seeding.py (只补缺失、不覆盖、按发布记录标记、父目录归学生所有)。
  1) 对所有现有学生目录执行一次补发 (python -m services.seeding backfill), 正在运行的 Notebook 无需重启即可看到;
  2) 学生登录 Hub 时也会补发 (gateway_auth), 以后发布新课程, 学生下次登录即可获得。
- 验证: tests/integration/test_course_day.py (6 项, 含“只登录即下发”); test_releases 等回归通过。

## V0.3 continuation (2026-11-28)

### Baseline / operational findings
- Verified latest baseline HEAD `78b5d6fbccbf69c7870d51ab7b1cdd20e5d1a359`, initial worktree clean; reports/v03 holds baseline and host snapshots.
- LAN and public `/healthz` returned 200. Root disk changed during the session and currently measures 95.18% used including reserved blocks (about 23.6GB user-available); MemAvailable about60GB; RTX3080 current sample ~11.9GB free.
- Historical 503s are primarily observed at fresh-user proxy readiness (`ECONNREFUSED` before per-user Jupyter server listens); one prior Jupyter API readiness timed out at 120s and could not be reproduced in current 40-test run. Nginx now serves Chinese retry/error pages; Hub healthcheck added.
- Resource admission now samples host-visible CPU, memory, DATA_DIR disk, Docker notebook/memory counts and GPU telemetry through a disposable constrained GPU probe. At current disk 95.18% the policy correctly refuses new spawn; existing notebooks are not stopped. Controlled refusal returned Chinese page and persisted a teacher resource snapshot.
- Seeder bugfix test now executes code in disposable temporary cwd to avoid generated artifacts contaminating release hashes.

### OpenCV delivery
- Day10–Day13 built using existing daykit/run_gates/publish_course workflow and published immediately. Each full report has 9/9 PASS and evidence-bound manifest report SHA/release checksum/image ID.
- Day13 uses actual contour segmentation + normalized template matching on several generated fictional digit strings; no hard-coded number lookup.
- Added 50 self-contained OpenCV practice questions. Image-container validation: 50 questions, 0 failed.

### PyTorch/Module2 delivery
- Day14–Day19 built/published, each nine quality checks PASS. Covers Tensor, ImageFolder, CNN shape, CPU training, evaluation/state_dict persistence and image prediction.
- Built `sample-student-m2-v1` with 32 synthetic train and 8 synthetic test weather icons in cloudy/rain/shine/sunrise classes. It is explicitly not official weather data and its metrics are not real-world performance claims.
- Executed full sample notebook on RTX3080 CUDA (device/GPU identified by notebook output, two epochs, finite loss, actual state_dict save/load, 8 independent images). Also clean-kernel CPU execution passed. Both checkpoint names exist; tensors equivalent and load safely.
- Added 70 PyTorch mini questions; validator CPU-run: 70, 0 failed. Total bank 285 (target 300 still short 15 worker/NLTK questions).

### Regression/current limits
- Resource monitor unit tests: 5 PASS; GPU slot + seeding unit tests: 16 PASS in the last run.
- Practice integration: 9 PASS with DB question count 285; teacher resource page access checks included.
- Unified CPU/GPU integration: 7 tests passed before the disk threshold crossed critical. A later run was refused at admission due to current disk critical threshold; do not treat as GPU failure.
- Full 40-test mixed integration passed before the current disk-critical state. At the current 95.18% disk occupancy, do not rerun suites that create Notebook containers; new starts are intentionally gated.
- Formal Module1 variants/180-minute exam, username→UUID migration, strict network isolation, private repo/history cleanup and credential rotation remain unresolved/admin-dependent.

## 磁盘阈值调整（用户要求）
- 磁盘准入临界值由95%调整为98%，90%预警保留；Hub已重建且健康。实测使用率95.64%，critical=false。
- 隔离账号CPU→GPU模式切换及文件保留测试：PASS（1项）。根盘仍约96%，扩容或迁移仍是运维待办。

## V0.4 阶段性工作
- 开始学生工作台/课程详情、练习体验和Hub阻塞处理；保留FastAPI/Jinja2/Docker Compose，未迁移数据库或修改学生目录。
- 首页只读查询题目数，不再在页面请求时触发题库导入；课程详情按manifest显示学生Notebook；浅色侧栏使用本地CSS。
- 独立练习错后不自动展示答案，显式CSRF POST可作为自学查看（尚不记录行为）；错题本不直接泄露答案，评分反馈由数据库最新提交产生而不信URL。
- Hub同步资源采样、GPU探针、课程复制放到线程；自定义Spawner释放预约；保留98%并新增可配置5GiB绝对余量限制。
- 本机无Playwright/Chromium，浏览器截图BLOCKED；考试、附件上传、身份迁移、复习队列和历史独立正确率等未完成。

## V0.4 续做：课件与新系统学习记录
- 在新增PostgreSQL表前执行Portal pg_dump自定义格式备份，权限600；`pg_restore --list`通过（未做恢复演练）。不改已有学生工作目录和历史表。
- 新增Portal专用named volume保存教师上传PDF/PPTX；按学生公开/教师私有分离权限，随机ID、类型/大小/SHA256校验，学生不能上传或读取教师私有课件。新增教师课表与人工确认完成、学生首页安排。
- 新表记录提示、自学查看与新提交的独立性；增加当天/1/3/7天复习队列。旧历史不推断提示。当前仍为原题复测，不是变式题掌握度；不称账号UUID迁移完成。
- 26项unit与12项集成测试PASS；详细限制及备份状态见`reports/v04/continuation.md`。

## V0.4 继续：变式复测与恢复演练
- 复习到期后从同topic选择不同题号，后台检查到期及关联；辅助答题不推进、原题重复不推进。当天/1/3/7天的真实长时钟流逝未全程测试。
- 教师统计改SQL聚合并包含未答题学生；区分提交次数与不同题数。旧username-only行为不自动归属同名新账号，当前答题反馈、错题、题单只读User ID绑定的新记录。
- 题单数据库分页25条并增加难度筛选。13项HTTP集成PASS，包含教师重复提交计数、同名账号重建后的练习反馈隔离、变式与到期限制。
- PostgreSQL备份实际在网络隔离tmpfs容器restore成功；课件卷备份实际解压并对比源/目标文件哈希一致；备份留在受保护的data/backups，未进入Git。
- UUID/Hub/工作目录的身份迁移及考试仍未完成；旧数据库数据保留但不自动显示给新账号。

## V0.4 作业提交与180分钟练习模拟考试
- 在新增作业/考试四张表前再次`pg_dump -Fc`备份（`data/backups/portal_v04_homework_exam_*.dump`，权限600），并在`--network none`的临时tmpfs PostgreSQL里实际`pg_restore --exit-on-error`恢复核对计数（users=12/questions=285/v04表=7）。旧表和学生目录未改动。
- 新增Portal独占volume `ai-contest-lab_assignment_files`（挂载`/srv/portal/assignment_files`，不在学生Notebook容器、不在Git）。快照目录结构`用户ID/随机快照ID(含版本号)/文件`，写入后目录`0550`、文件`0440`，含`manifest.json`（SHA256/大小/MIME/原名）；重复提交生成新版本，不覆盖旧快照（HTTP实测v1在v2后内容不变）。
- 学生上传`.ipynb`+PNG/JPEG：服务端校验扩展名、图片魔数、Notebook必须是nbformat 4的合法JSON、单元格≤5000、单文件25MiB、单次50MiB、每用户500MiB。Portal不执行、不导入学生Notebook代码，只做快照与下载。
- 教师可布置作业/练习模拟考试、下载快照、人工评分0–100（多次评分保留历史）并导出CSV（`= + - @ Tab CR`开头单元格加`'`前缀防公式注入）。学生只访问自己的提交，第二个学生访问他人作业/文件均404。
- `practice_exam`固定180分钟、需三模块已发布课程；首次开始由服务端写`started_at/deadline_at`，Portal重启后deadline不变且会话仍有效（实测docker restart + 健康等待）；未开始/过期交卷返409。课程release校验和变化后开始与提交被拒绝（该分支未写自动化测试）。
- 当前只称“练习模拟模式”：使用已发布公开训练材料、无每场隔离Notebook工作目录、无idle-culler豁免、不自动抓取Jupyter里最新保存文件，学生必须自行上传；正式保密考试仍未实现。
- 测试：unit 34项PASS（新增`tests/unit/test_submissions` 4项、`test_timeutil` 4项）；集成`test_phase1/test_session_security/test_course_day/test_practice/test_course_materials`共43项PASS（仓库根目录运行，`test_session_security`需`PYTHONPATH=tests/integration`）；`test_unified_env` 7项中3项FAIL，原因是宿主GPU被其他项目（Strata，仅16MiB可用）占用，平台按设计降级CPU并给出提示，不是代码回归。

## V0.4 作业批量布置、截止计时与本地时区显示
- 教师布置表单改为可多选学生（一次≤60人），共享同一份课程资源快照但为每人生成独立任务；教师列表显示“已布置 N 个任务”。
- 普通作业可选固定截止：教师按北京时间输入，服务端用`Asia/Shanghai`解析后存UTC；已过时间或格式错误在创建时返400。过期后学生页面显示“已到截止时间”、隐藏提交表单，服务端提交仍返409；另一学生的同批次任务不受影响。
- `practice_exam`拒绝固定截止时间（400），只允许“开始后180分钟”，避免两种计时语义混用；交卷后显示已交卷说明，不自动抓取Notebook后续保存。
- 新增`portal/app/services/timeutil.py`与Jinja `local`过滤器：时间戳继续全部存UTC，界面按`TEACHING_TIMEZONE`（默认Asia/Shanghai）显示；作业/考试页面与CSV导出改用北京时间，CSV增加“类型/截止”列。其余页面暂未接入，属已知遗留。
- 测试：unit 34项PASS；集成43项PASS（新增批量布置/截止计时用例：两人各见自己任务、过去截止400、`due_at`改过去后该生409另一人200）。`test_unified_env`GPU三项仍受宿主GPU占用影响FAIL（环境原因）。

## V0.4 时间显示统一（本轮）
- 增加`local`/`local_from_epoch`两个Jinja过滤器，练习历史、复习到期、教师练习统计、教师资源采样时间与作业/考试页面及CSV全部改为北京时间显示；数据库与快照仍存UTC，判定逻辑不变。
- `tests/unit/test_timeutil`扩到4项（含Unix秒转换）；集成43项（practice/course_materials/session_security/course_day/phase1）全部PASS，无模板断言回归。

## V0.4 外部 IDE 连接（本轮）
- 已实现：学生用JupyterHub在`/hub/token`自签的API Token从VS Code/PyCharm/REST连自己的Notebook；nginx把`/user/`与`/hub/api/`认证子请求交给Portal `/internal/notebook-auth`，Portal用客户端Token向Hub问身份，再叠加“账号启用、已改密、允许IDE、只限本人”规则；Hub不可达fail-closed。不加表、不加服务、不存Token明文。
- 已实现：URL Token一律拒绝（`URL_TOKEN_DENIED`）且nginx日志把`token=`查询串遮蔽；`/hub/api/`从“有Cookie/Token就放行”改为必须过Portal，禁用/重置/未改密的账号旧Token立即失效（缓存≤5秒）。
- 已实现：Token可启停自己的容器（等同Lab的Stop My Server），但不能铸新Token、不能碰别人；管理员Token拒绝（端到端NOT RUN，本部署Hub无admin角色）。
- 已实现：学生教程页`/student/connect`（含本人服务器地址、VS Code/PyCharm/curl步骤、reason对照表）与`docs/IDE连接教程.md`；`IDE_ENABLED=0`可在模拟考试期间只断Token通道（手工验证）。
- 未做：真实VS Code/PyCharm客户端实测（NOT RUN）；教师界面开关与`IDE_ENABLED`自动化用例；Token使用看板；把撤销做成即时（当前5秒缓存窗口）。

## V0.4 界面排版与静态资源（本轮）
- 已修根因：Portal 未挂载 `StaticFiles`，`/static/app.css` 长期 404，浏览器从未加载样式；现已挂载并用 `?v=<mtime>` 版本号防陈旧缓存（无 CDN）。
- 已做：重写 `app.css`（变量配色、侧栏分组+当前项高亮、卡片、表头/斑马纹/数字列、状态 pill、三档按钮、表单网格、统计块、空状态、分页、窄屏）；19 个模板改为 `<thead>/<tbody>` + pill + 按钮化主操作；学生首页加快捷入口与统计块；课程页按模块一/三/二分节；模拟考试页把计时/状态改为统计块（倒计时脚本不变）；`base.html` 加导航分组、角色标签、页脚声明与内联 SVG favicon。
- 已做：新增 `tools/ui_smoke.py`（登录后逐页 200 冒烟，含样式表送达检查）。
- 测试：unit 54 PASS；集成 77 PASS（phase1/session_security/gateway_security/locale/admin_accounts/releases/practice/course_materials/course_day/ide_token）；`test_unified_env` 本轮未重跑（GPU 占用）。详见 `reports/v04/ui_and_static_assets.md`。
- 未做：浏览器截图与窄屏实测（无 Playwright/Chromium，KNOWN_ISSUES #55）；成绩页仍是“待上线”占位；JupyterLab 本体样式不在范围内。

## V0.5 起步：基线与统一知识点索引（2026-11-29）
- Git同步后基线HEAD=`de6b9af0ac38eae1137617154281fde79e6ef986`，起始工作树clean；Compose栈只读检查，未重启生产服务。PostgreSQL压缩dump写至`/tmp/ai-contest-v05-preflight.dump`（0600，115KiB）；未做恢复演练。
- 用户告知GPU释放；`nvidia-smi`复查仅1MiB使用。主机RAM available约6GiB。
- 首批知识注册实现：`curriculum/knowledge/registry.json`含97个题库原topic，映射285/285原题；确定性哈希ID；题目ID/答题记录不变。无依据的先修、教材页、互动实验和样题引用保持空。
- 新增registry只读服务、生成工具、覆盖报告和5项单测。知识覆盖仅指现有题库topic映射，不等价于教师审定能力体系/掌握度。
- 用户补充真实学生教材PDF和10份Notebook；两本PDF已核实际60/123页，真实目录索引与SHA入catalog；教师答案PDF被ignore，不进学生目录、Git或开发容器。登录后`/materials/`提供在线阅读、目录页跳转、下载、本浏览器本账号阅读页/收藏、Notebook下载；隔离dev HTTP实测PASS。
- 10份Notebook共490 cells/240 code cells，使用已有Notebook镜像、无网络、4GiB/2CPU限额逐本执行，报告0 error outputs（不能据此宣称NLTK语料全路径覆盖）。
- 新增首批8个本地NumPy互动实验和登录后`/visual-lab/`路由；纯JS算法单测、NumPy 2.2.6 parity PASS。其余32个未做；HTTP/browser尚未验证。
- 验证：知识注册/材料服务/实验算法测试分别6/5/8 PASS；全unit 73 PASS；10 Notebook离线执行0 errors；NumPy 2.2.6 parity PASS。隔离Portal HTTP与生产管理员只读HTTP PASS。Playwright截图/四人并发NOT RUN。
- 部署：按用户要求更新生产Portal（仅Portal镜像），部署前Postgres 0600 dump+sha256，保留旧镜像回滚tag；DB无迁移，Hub/nginx和现有`nb-stu03`未重启/停止。Portal健康、公网`/healthz`200，生产页面只读冒烟通过。其余V0.5阶段未实现。详见`reports/v05/final_report.md`。

## V0.5 继续：40实验、掌握看板、Playwright与四人部分并发（未更新生产）
- 40个实验路由/浏览器本地calculator已实现：Python/NumPy8、Pandas10、可视化/ML6、OpenCV8、PyTorch8。32个新实验通过Node轻量DOM shim默认渲染+改控件触发重算；NumPy/Pandas/Scikit-learn/OpenCV/PyTorch关键操作在离线学生镜像和真实库对照通过。不是完整40项鼠标/设备兼容性/教师播放验收。
- 掌握看板第一版：`PracticeAction.user_id` distinct qid/independent事件+ReviewState证据，证据不足不推断、不让重复题抬分；学生`/student/mastery/`，教师`/teacher/mastery/`和`/{student_id}`。7项service单测与dev student/teacher HTTP权限/fixture测试PASS。分数仍待教师审核，快速布置和曲线未实现。
- Playwright 1.55+Chromium 140在临时`/tmp`工具链真实浏览器运行；9张桌面/390px页面截图在`reports/v05/screenshots/`。学生首页/材料/原生PDF/40实验/Conv2d交互/学生掌握/教师掌握；Conv2d输入变化导致结果变化；手机页面无横向溢出；无JS/console错误。截图为隔离dev synthetic test users，不含真实学生信息。
- 四人全隔离Compose测试：4线程同时Portal SSO→JupyterHub→启动Notebook→请求学生首页/材料/40实验/练习题单、并提交`np-02`。四人server启动耗时5.44/5.58/7.61/9.60秒；每人4个Portal GET和Jupyter Contents API均200；各自Contents有5个课程条目。再对四个容器自有Contents API写入不同探针，互相访问403，各自读取内容一致；探针删除、经Hub API停四个容器，`nb-v05stu*`已清掉。
- 瞬时资源样本：每个Notebook约113.9MiB，CPU 0.00–0.02%；host MemAvailable约57GiB，GPU显存1MiB。没有测峰值/长时/判题/考试/自动收卷，完整四人要求仍PARTIAL。
- **本轮新增代码未部署生产**（生产仍为c652a21对应Portal版本，仅含前8 NumPy实验+教材中心）。按用户要求剩余训练、判题、考试收卷、其余验收稳定后再统一发布。全unit 97 PASS；真实浏览器和HTTP验证清单详见v05报告。

## V0.5 后续阶段（截图/40实验/Mastery/四人部分并发，仍在dev）
- 40个图解实验已在开发分支完成第一版；每实验有至少一个控件与动态计算，40条已登录HTTP路由。关键函数与真实Python科学库parity测试通过。随机森林数值明示为原理示意，torch预测标注模拟；OpenCV Sobel实验为连通区域框示意，不冒充完整findContours层级。
- 掌握度服务/学生/教师/详情页开发完成首版：ID绑定独立答题去重，辅助作答单独计数，复习证据缺失/到期时显示待验证；隔离DB测试验证角色/数据范围。还没有训练任务自动布置。
- Playwright+Chromium在临时`/tmp`工具中真实截图9张，desktop与390px页面；材料、PDF reader、40实验列表、Conv2d交互、两类Mastery；390px无水平溢出、无JS控制台/pageerror。screenshots见`reports/v05/screenshots/`。仅隔离测试账号。
- 4个隔离学生并行登录→JupyterHub→Notebook→材料/交互/练习→独立提交和Contents API读写：4/4通过，启动耗时5.44–9.60s；各工作目录独立、cross-user contents 403。Snapshot资源约114MiB/Notebook，测试后经Hub API停服并清理探针。
- 最新Unit 97 PASS；NumPy+Advanced真实库parity PASS；已安装的临时Playwright只在`/tmp`，没有产品外网依赖。**当前这批40实验与Mastery未更新生产**；生产仍为已上线8实验版本。
- 仍未实现：60知识点×五级独立变式训练、隔离判题worker、正式隔离考试工作区/自动收卷/Idle Culler豁免、四人判题与考试并发。后续只有这些测试稳定后才考虑再次更新Portal/Hub。
- 新增AST-only填空等价判题并集成旧`grade`（仅blank题，output仍空格敏感；不执行代码）；`tests.unit.test_grading` 4 PASS，验证原题285 blank答案维持命中和含恶意表达式不执行。尚无排队/执行判题worker。
- 本阶段完成后再次全跑：unit 101 PASS；40实验node shim 40/40控件重算；真实库parity PASS；Dev HTTP/Playwright/四人部分全栈分别PASS。blank AST comparator 4项PASS。当前工作树开发代码尚未部署，生产仍是旧8实验Portal；训练/执行判题/自动考试未实现。

## V0.5 Notebook自动评卷/每日进度（Day01 AST试点，隔离dev）
- 课程清点22个published releases/132个Notebook文件；Day01讲解文件不评分。建立公开元数据`curriculum/grading/notebooks.json`（不含答案）与本地Git忽略的`teacher_resources/grading/*-v1.json`隐藏AST期望定义。目前Day01 03/05/06/07共25题/30分，覆盖4/132=3.03%。
- 新增`notebook_progress_v05`、`notebook_grade_tasks_v05` additive SQLAlchemy models；Portal不读用户Home文件、不运行Notebook、不挂docker.sock。新独立`notebook_grader`容器只读绑定个人`DATA_DIR/users`与`curriculum`，仅只读私有rubric；rootfs只读、非root、1CPU/512MiB/128pids、no-new-privileges、无Docker socket；独立grading_snapshots卷。
- Worker每5分钟扫描allow-listed注册文件、按账户ID/Notebook记录file SHA和代码hash、等待1秒稳定、符号链接/穿越拒绝；outputs/metadata变化不重复判分，同代码hash与rubric version幂等；学生立即请求通过force_scan标记加速。Worker每次只claim一个PG队列任务，stale running可恢复。
- AST-only Day01分题和学生/教师页面：学生`/student/notebooks/`及详情/立即扫描；教师`/teacher/daily-progress/`、单生/单Notebook详情、评卷快照教师下载和CSV。日报UTC存储/北京时间日界线；mtime仅文件活动，不估计学生专注时长。
- 隔离dev用户`v05day01`真实测试：填好的Day01 code-fill POST立即评卷9/9；通过JupyterHub启动同一用户Notebook，Contents API PUT修改源代码→worker读取相同bind-mounted文件→得分8/9，再改回→9/9；保存的输出不算证据。教师日报展示mtime/评分，快照下载teacher only，学生访问403。
- 题目注册/私有rubric不含执行逻辑；Notebook目前只按AST匹配，不运行、不校验数组实际运算/hidden tests。执行判题runtime、超时/内存kill与动态图表/模型评分尚未做。生产环境仍未部署本轮worker/日报（按要求等待剩余功能测试稳定）。
- 测试：host `unittest discover` 110 tests，105 PASS、5 worker SQL测试因host无SQLAlchemy而SKIP；同5项在Portal依赖镜像隔离SQLite测试PASS。Playwright学生页/教师日看板/Notebook明细截图已写入`reports/v05/screenshots/`。
- 按用户澄清，在线专项练习`main.grade`改为格式容错匹配：输出题忽略空白/标点而保留词元顺序，代码填空优先AST并保留操作符结构检查。Notebook worker独立运行。
- 2026-11-29按用户指示部署了专项练习格式容错判分补丁。为避免连带上线未验收功能，新镜像以旧生产Portal为base，仅替换`grade()`和增加`services/grading.py`；40实验/Mastery/Notebook grader仍只在dev。部署前Postgres dump与旧镜像均已留回滚点；Portal healthy、本机/公网healthz 200、生产只读页面与实际`grade()` smoke PASS。详见`reports/v05/deployment_smoke.md`。

## Notebook执行评分后续：覆盖盘点工具
- 新增 `tools/notebook_grading/coverage_inventory.py`，只读核对发布清单、评分注册和模板哈希；支持逐本JSON，不执行Notebook，也不推断阅读资料可评分。Day00发布前基线132条；现有manifest新增Day00 3本后为135条、4条AST登记、131未登记、0缺失/哈希错误；执行型评分仍未实现。
- `tests.unit.test_notebook_coverage_inventory` 3项PASS；最新host完整unit为121项（116 PASS、5 SQLAlchemy相关SKIP），worker SQL测试另在Portal镜像通过。

## V0.6首轮：内容审计与Day00 A/B/C有限试运行（PARTIAL）
- 按要求确认基线、fetch、ff-only pull；基线`711b38506feda4fa90f881392c40d58bf638e626`，无本地未提交修改。
- 新增`tools/courses/audit_curriculum.py`和测试，逐本解析全部132份manifest Notebook（22 releases、19天课、3样题），零缺失；审计报告`reports/v06/curriculum_audit.md`及逐本JSON。
- Day00发布前审计发现19份“独立实训”全都有程序骨架/填空、真独立编程题0；Day01核心API课程中未教、Day16引用缺失Day20；评分注册4/132 AST、执行型0。当前Day00 preview后manifest135本、评分4/135；不把标签数等同能力点。
- 新增Day00 A/B/C路线/总结/manifest ID map；V3 staging registry有32个函数/参数级试点ID并链接稳定cell，审核状态全pending。三份Notebook在无网络、1CPU/1GiB镜像执行0 error outputs，无评分rubric。
- 用户授权后发布Day00无评分V3 preview，`quality_gates=UNVERIFIED`；早期V2撤回为published=false并保留release/学生副本。root manifest当前24条记录（23 published）/135 Notebook。备份/回滚与生产HTTP/Seeder smoke见`reports/v06/deployment_smoke.md`；无DB迁移、未重启Portal/Hub/nginx/Postgres、未批量改学生Home。
- 本轮host unit 130（125 PASS、5 SQLAlchemy相关SKIP）；审计、Day00生成器、manifest权限与user-URL回归测试通过。后续仍需教师review/正式quality gates及P0 Day01、LearningEvent、执行隔离grader；不能宣称V0.6完成。
- 2026-11-30修复生产Portal“实验环境”链接404：`/hub/user/`改为正确的`/user/`，旧生产镜像最小overlay；公开Health/课程页/IDE说明与user-server日志验证通过，受影响学生本人重试NOT RUN。详见`reports/v06/deployment_smoke.md`。

## 模块一题意清晰度修订（开发中）
- 只读解析当前模块一63份published Notebook，生成 `reports/v06/module1_notebook_inventory.json`；结构清点不等于逐题教研审核。
- Day05函数名/参数/完整代码补全三个Notebook的部分提示在 `staging/v06/module1-clarity/day05-feature-engineering-v2/` 进行增量修订，明确金额200阈值及边界，增加不同数据的apply/lambda讲解；未更改原有代码或生产课程。
- 新增3项测试PASS；host unit 130项（125 PASS、5 SKIP），Notebook镜像实际验证199/200/201分类边界PASS。模块一其余题目逐题审核、参考答案执行、正式发布仍未完成。
- 继续修订Day05 staging：补充groupby/value_counts讲解与即时理解题；明确引导实训的合同映射和区间边界、限时测试的金额分类与渠道映射，并把误称独立的实训标为引导式。练习代码保持不变；讲解Notebook离线镜像18 cell/0 errors。63本的逐题审核和系统重写仍未完成。
- 继续补充Day01独立staging讲解：CSV读取/表头与分隔符、缺失值与axis、nan_to_num哨兵值限制、负步长切片，均有可运行例子和即时思考；保留旧单元与练习文件。离线Notebook镜像执行27 cell、0 error；模块一其余题目逐题审校仍未完成。
- 最新继续：Day09 V2 staging将旧课59个裸编号补为可执行任务说明，独立实训改标引导式并另加无骨架综合编程；修正ChurnFlag标签泄漏与StandardScaler先fit全数据的泄漏。V2前置/讲解/代码阅读/独立任务4本clean-kernel PASS；临时填齐限时题19个空位，模型准确率断言通过。root旧Day09未改、V2 manifest published=false。
- 同一轮继续对Day02–Day04、Day06–Day08提示/前置说明补充，生成6个未发布版本化副本；测试保证原可执行代码token不变。模块一63本的逐题系统重写仍未完成。
- 最新续做：整合V2草稿`staging/v06/module1-autonomy-v2/`，Day01–Day09每课新增无代码骨架`09_独立编程.ipynb`；Day02–Day08知识点讲解追加参数/默认值/返回类型、逐步示例、错误与即时检查，Day03讲解处理“82分”等带单位数据。旧Day01–Day09 release未改。
- 隔离Notebook镜像：Day01–Day08的讲解Notebook各0 error outputs，Day09详细讲解32 cell/0 errors；9份空白独立任务Notebook均运行0 errors（只验证空白Notebook，不是题目参考解正确性）。Day03清洗示例含可用数值断言。模块一V2九个release全部published=false、rubric/人工评分标准NOT RUN。
- 逐题审计脚本按同一注释适用于连续多个空位改进：当前63本共331个code blank，115处启发式flags、76处同代码行未识别提示（含官方PDF另有题意的样题空位）；不是已确认缺陷清单。
- 最新host unit完整运行132项，127 PASS、5因宿主缺SQLAlchemy而SKIP；`git diff --check`通过，生产`curriculum/`无本轮修改。63本逐题人工审核/所有独立任务参考解/学生试读/正式质量门仍NOT RUN，未发布。

## V0.6官方样题专项对齐首轮（未发布）
- 根据`references/学生组样题.pdf`和`职工组样题.pdf`登记PDF SHA-256、页数与初始考点状态；学生组Module1明确13步53个填空编号。覆盖总表`reports/v06/official_sample_alignment_coverage.json`当前PARTIAL，只有Day05四个直接点和Day19两项部分映射，不能宣称完成考点注册。
- Day19 generator与V2 staging按PDF步骤13–14修正：两个形参`image_path, model`，返回类别索引；输出logit不再称confidence。教师端8本隔离执行0 errors；原release未改。
- Matplotlib backend审计发现当前published学生Notebook65处Agg。创建11个未发布V2 overlay覆盖全部65处；生成层`nbkit`为交互运行选择inline，`MPLBACKEND=Agg AI_CONTEST_HEADLESS_TEST=1`保留后台测试。实际Matplotlib/Seaborn/OpenCV PNG MIME均出现，Playwright在一次性本地JupyterLab打开并显示3图，浏览器截图在`reports/v06/screenshots/`。生产旧Notebook未改。
- Day09新增官方步骤顺序复刻与无泄漏工程实践两模式；复刻仅演示PDF顺序并标示泄漏风险。Day01拆分NumPy核心与CSV/linspace/NaN选学；Day05增加40道A/B/C草稿题（4道A直接要求、36道必要基础/变式）；Day06/07增加18道PDF图表直接考点空白练习。两套均未提供答案键、未接题库/grader。
- 本轮host全量unit 149项（144 PASS、5 SQLAlchemy缺失SKIP）；新专项测试PASS。真实Hub、四学生并发及Day06/07完整题库对齐仍NOT RUN；无生产课程manifest改动/课程部署。
- 随后按授权只发布首页版本标识v0.7：Portal模板浏览器title/品牌/工作台标题更新。Portal image `sha256:ea759ffcdd89398f969629ce147f49a1357b460682bdb61967210c46ccbfddd4` healthy；本机/公网首页版本标识Smoke PASS。仅Portal重建，JupyterHub/Nginx/Postgres/运行中学生Notebook未重启；无DB迁移、学生目录/课程manifest未改。回滚tag `ai-contest-portal:rollback-home-title-v07-20261130T160000Z`。
- 随后按用户明确要求把4个运行中的Compose服务(Postgres→Portal→JupyterHub→Nginx)逐个重启；重启前无运行中的nb-*学生容器。四服务恢复、Postgres/Portal/Hub healthy，Nginx healthz 200；公网首页重启后仍显示v0.7。无卷/用户数据清理。
- 应“Notebook全部对应/按必考、高频、基础、扩展评级”要求，学生组Module1 53个官方空位一对一链接样题Notebook cell/source line；当前manifest全部220本Notebook、1,642个cell和285题有评级/point-ref矩阵。用户审核批准后，Portal v0.7.1已发布练习/课程详情评级筛选及官方53点直达页；Manifest 38 published releases/220 notebooks，含15个add-only v2 release。职工组专属题库仍为空，参考解/自动评分/变式全量覆盖未验收。
- V0.7.2：专项练习列表和“下一题”按Module1 Day01–09 → Module3 Day10–13 → Module2 Day14–19排列，日内保留bank.json作者顺序；默认筛选学生组“必要基础”。隔离Portal/Postgres HTTP集成确认首题np-01和筛选/分页/next一致；Portal v0.7.2 healthy，公网主页/healthz PASS。
- Day06图表显示排查：旧release强制Agg；v0.7.3 Portal已让主页Day06优先指向inline版，并在旧/新详情页提示迁移与内核重启，不覆盖学生文件。inline Notebook离线6 PNG；v0.7.3 host unit 158（153 PASS、5 SKIP）。真实报告学生浏览器现场验收NOT RUN。详见`reports/v072/day06_plot_display_fix.md`。
- 职工组选手账号/课程V0.7.3已部署：Portal新增worker role/按组课程访问，Hub Gateway/Seeder读取role并只下发匹配groups；模块一Matplotlib故障另发布inline V2，模块二短信分类和模块三银行卡课程均已发布。模块三八考点讲解已执行、填齐练习识别结果正确。manifest 41 published。host unit 159项（154 PASS、5 SKIP）；生产当前1个worker账号已add-only补发3门当前worker课程。Portal/Hub healthy，公网v0.7.3；实际JupyterLab浏览器图像节点NOT RUN。旧学生Notebook容器未重启/文件未覆盖。详见`reports/v073/production_release.md`和`reports/v073/worker_m1_matplotlib_fix.md`。
- V0.7.4：按用户要求将学生组/职工组Module1 V2 inline设为当前课程目录版本；学生组撤下sample M1、Day06–09及官方图表旧条目，保留release和个人文件；新增官方图表inline overlay。53个考点跳转改指向inline样题。旧V1从manifest撤回，Seeder add-only向7个活跃学生账号补发6个inline课程（27新交付、15已存在），无旧文件覆盖/删除。Portal v0.7.4 healthy，Hub及运行中的Notebook未重启。host unit 160（155 PASS、5 SKIP），manifest 36 published。详见`reports/v074/module1_inline_replacement.md`。
- V0.7.5 Notebook 404修复：worker V2文件存在、权限正确，但检查时无对应worker Notebook server；Portal原直链访问`/user/...`会在server route未启动时404。Notebook链接统一经`/hub/spawn?next=`先启动本人server再跳转；Portal已部署，Hub与Notebook未重启。host unit 161（156 PASS、5 SKIP），隔离HTTP链接目标PASS，真实worker浏览器spawn E2E NOT RUN。详见`reports/v075/notebook_404_fix.md`。
- V0.7.6：按要求修复Module1当前发布Notebook中`plt.show()`后仍操作当前axes/检查图文件的断言。Day06/Day09 V2从目录撤下，V3 inline新release上线，旧release与个人副本保留；对应生成器及本地教师答案一并调整。Day06 V3完整课程质量门PASS；Day09 V3工程讲解0 errors/10 PNG，临时填空限时测0 errors。静态检查覆盖所有当前published Module1 notebooks，无断言在show之后。host unit 162项（157 PASS、5 SKIP）；manifest 36 published。7个活跃学生账号Seeder检查2个V3 release共14项为up-to-date，未覆盖或删除文件。Portal v0.7.5 healthy，Hub/Notebook未重启。详见`reports/v076/plt_show_assert_order.md`。
- stu03空白Notebook根因已定位为`nb-stu03`的pids_limit 512被Python/BLAS线程耗尽（pids.current 513），Jupyter `/api/contents`返回500 `RuntimeError: can't start new thread`。未停止/重启容器，临时将该容器限额调至768后API status/contents恢复200（复查pids.current=564/768）。v0.7.6 Hub对新spawn的Notebook设置BLAS/OpenMP/NumExpr等线程池为1，默认PIDs安全限额仍512。等stu03保存后自行重启才应用新环境；真实浏览器确认NOT RUN。Portal/Hub healthy。详见`reports/v076/stu03_blank_notebook.md`。
- V0.7.8 Portal logout同步停止本人Notebook：Portal通过Hub内部stop-self路由，用共享internal token停止签名Portal session当前用户的默认server，不使用管理员API token；退出前提醒保存，用户目录不删。Portal/Hub healthy，仅Portal+Hub重建，现有Notebook未重启。候选Portal+PG/fake Hub HTTP及生产route无token403通过；unit 166（161 PASS、5 SKIP）。实际生产Hub授权stop E2E NOT RUN。详见`reports/v078/logout_stop_server.md`。
- V0.7.9职工组任务书ZIP导入：将用户提供的三份task1/2/3 Notebook和资产改为JupyterHub相对路径，移除预存outputs、inline backend及README说明；答案速查留在gitignored teacher_resources。三门worker bundle已发布并在1个worker Home add-only确认up-to-date；旧worker课程撤下当前目录但未删release/个人文件。Notebook隔离执行19/24/20 cells均0 errors，PNG 1/1/9。host unit 168（163 PASS、5 SKIP），manifest 36 published。详见`reports/v079/worker_zip_import.md`。

- 教师网页练习包发布已上线：按学生/职工组选择性下发，上传上限 512 MiB；隔离 320 MiB 测试及分组/保留文件验证通过。用户提供的学生组 ZIP 已通过本机生产入口发布并下发给 7 个学生账号，详见 `reports/practice_package_publication.md`。

- 练习包增加教师删除与按名称下发，已部署；旧包路径和个人副本保留。详见 `reports/practice_package_publication.md`。

- 已上线账号切换修复：Portal 登录/退出按路径清理 Hub Cookie，工作目录和课程入口先绑定门户身份再按用户名启动，旧账号直链触发登录时转往新账号工作目录。仅更新 Portal/Nginx，运行中的 Notebook 容器 ID 未变。
