# 决策记录
- D1 全 Docker 部署 (Compose + JupyterHub + DockerSpawner), 不开发原生/混合部署。本机 `.venv` 仅用于开发期校验样题 Notebook 与题库, 非部署形态。
- D2 Portal: FastAPI + SQLAlchemy 2 + Alembic + Jinja2 + HTMX, 静态资源本地化。
- D3 SSO: Portal 作为 OAuth2 Provider? 待评估: 首选 JupyterHub 自定义 Authenticator 通过 Portal 的 OAuth2 授权码流程。版本兼容性须在 Docker 可用后验证 (BLOCKED)。
- D4 task2 保存/加载文件名不一致: 保存 test_weather.pth 并同步复制 weather.pth。
- D5 天气 CNN 采用 200×200 输入, padding=2, 以满足 24×50×50 (见 docs/sample_analysis_student.md)。
- D6 职工组 NLP 向量化采用 TF-IDF (训练集 fit)。
- D7 (会话2) Docker 安装: 官方 docker-ce apt 源 + nvidia container toolkit apt 源。daemon.json 仅新增 nvidia 运行时。
- D8 账号: 门户 PostgreSQL 为唯一账号源。Hub 通过 PortalAuthenticator 调用门户内部接口校验 (共享令牌, nginx 屏蔽 /internal/)。Hub 设 allow_all, 授权由门户决定。
- D9 Hub 配置: base_url 保持默认 "/" (Hub 位于 /hub/); 卷路径用 {raw_username}; 用户名限定 [a-z0-9_]{3,32}。
- D10 安全参数: 每个 Notebook: user 1000:1000, cap_drop ALL, no-new-privileges, pids 512, mem 2G, cpu 2 核; 只挂载 DATA_DIR/users/<user>。
- D11 构建时使用 network: host (宿主 DNS 对 bridge 容器不可达); 运行时保持内部 bridge 网络。
- D12 限流: 账号 5 次/5 分钟; IP 50 次/5 分钟 (避免共用 NAT 误伤)。
- D13 portal 使用 uvicorn --forwarded-allow-ips *, 依赖"端口不对外发布"这一前提。
- D14 Hub 使用固定 IP 172.28.10.10 (compose ipam 子网 172.28.10.0/24, 环境变量 DOCKER_SUBNET/HUB_IP)。Notebook 缓存 Hub 地址, 重启 Hub 时地址必须不变。
- D15 运维命令 `app.cli set-password` (审计记录); 测试账号每次运行时重置为已知密码。
- D16 (2026 统一架构) 只维护一个学生镜像 ai-contest-notebook:stable。CPU/GPU 不再分开镜像, GPU 作为启动时资源选择。
  - 基础层 ai-contest-notebook-base:cu130 (由 docker/notebook-gpu/Dockerfile 构建, torch 2.14.1+cu130), 上层 docker/notebook/Dockerfile 添加 OpenCV/NLTK 离线数据/办公与测试库。
  - GPU 准入: hub/services/gpu_slots.py, 上限 GPU_CONCURRENCY (默认4); 超限自动回退 CPU 并在环境变量 AI_CONTEST_GPU_MODE=cpu-fallback 中标记。
  - 权限: portal.users.gpu_allowed -> verify 接口返回 -> Hub auth_state。
  - 空闲回收: jupyterhub-idle-culler 2.0.0, IDLE_TIMEOUT 默认3600秒。
  - auth_state 需要 JUPYTERHUB_CRYPT_KEY (已写入 .env, install.sh 生成)。
- D17 基础镜像仍以 docker/notebook-gpu/Dockerfile 为可复现来源, 但不再作为独立学生镜像维护。
- D18 JupyterLab 界面默认中文: 语言包 jupyterlab-language-pack-zh-CN==4.5.post3 (PyPI 最新 zh-CN 包, 与 JupyterLab 4.6.6 一起使用, 实测翻译正常加载)。默认值通过 /usr/local/share/jupyter/lab/settings/overrides.json 设置 (插件 @jupyterlab/translation-extension:plugin, locale=zh_CN)。学生仍可在设置中切换语言。
- D19 单点登录 (SSO) 设计: 学生只在门户登录。nginx 对 /hub/ 与 /user/ 做 auth_request (门户 /internal/whoami, 只认门户会话)。通过后 nginx 把 X-Remote-User、X-Portal-GPU 与共享密钥 X-Gateway-Token 设置为 Hub 的请求头 (客户端伪造的头被清除)。hub/authenticator/gateway_auth.py 只在密钥正确时信任身份。学生容器与 Hub 同网, 但不知道密钥, 不能伪造身份 (由测试 test_gateway_security 验证)。/hub/api/ 不走门户会话 (API Token 认证), 以便教师脚本和平台服务使用。
- D20 账号权限规则 (portal/app/main.py can_manage / can_assign): admin 可管理全部账号并分配任意角色; teacher 只能创建和管理学生账号, 不能重置、禁用或提升教师/管理员账号。不能降级或禁用自己, 且至少保留一个启用中的管理员。

## D23 课程发布走 manifest, 不重建镜像
curriculum/manifest.json 是唯一发布清单 (sha256-tree 校验), hub 与 portal 都只读挂载 curriculum/。
发布/撤回只需 `tools/publish_course.py`; 已在线学生会下次登录/启动时自动补齐 (seeding backfill 亦可手动)。

## D24 每节课固定 9 项质量门
`tools/courses/daykit.py` 生成学生版+教师版, `tools/courses/run_gates.py <id>` 按 `tools/courses/gates/<id>.json`
跑 9 项检查, 报告写在 reports/courses/。不过门就不发布 (publish 有 --skip-gates 但必须写理由)。

## D25 Host admission is fail-closed for new spawns
Host MemAvailable, DATA_DIR disk waterline and Docker Notebook counts are sampled before server creation; GPU telemetry is queried by an ephemeral constrained container. `MemAvailable<4096MB`, GPU free VRAM<2048MB, telemetry failure, or disk>=95% blocks or CPU-fallbacks new sessions according to resource type. Already running Notebook containers are never killed by this gate. RTX3080 VRAM is not hard partitioned.

## D26 V0.3 generated-weather data is workflow-only synthetic material
Module2 sample uses program-generated cloudy/rain/shine/sunrise icons, clearly declares them non-official, and reports only synthetic validation/test behavior. Actual RTX3080/CUDA training and state_dict creation were observed, but no real-weather accuracy claim is made.

## D27 Quality evidence is bound to a release tree
`tools/courses/run_gates.py` reports release tree checksum, full required check set, notebook image ID and execution time. `publish_course.py --quality-report` verifies the report matches the current release checksum before recording PASS; pair-only/skip releases are explicitly UNVERIFIED. Bugfix snippets execute in temp dirs to avoid modifying immutable student material.

## D28 可查看但需标注时间的资源快照
Hub将聚合CPU/内存/磁盘/Docker/GPU指标原子写入独立named volume；Portal只读挂载，teacher/admin可看，学生工作台仅显示当前准入告警，不展示容器名称/账号。快照来源于最近一次spawn尝试，超过10分钟必须标陈旧，不代表实时容量。Hub拒绝时也持久化资源快照。

## D29 模块三/模块二公开课程与考试资源区分
Day10–19和sample-student-m2-v1是公开练习资源；合成数据、公开训练权重和答案学习内容不得用作秘密正式试卷。模拟考试/hidden test仍需独立权限存储和安全验收后才能发布。

## D30 V0.4渐进式工作台
课程详情只通过已发布manifest渲染安全相对Notebook路径；尚未上线的课件和作业入口明确标注。练习错后不自动给答案；显式查看仅为自学功能，目前未记录提示，不能视为考试模式。首页不触发题库导入。

## D31 Portal专用课件卷与历史数据边界
课件以随机ID和SHA256保存在Portal独占Docker named volume；教师专用文件的服务端读取必须检查角色，不能进入共享Notebook目录。新增练习行为表使用当前User整数ID，旧username历史不补造提示数据；这只是增量记录，不是完整UUID身份迁移。数据库新增表前创建pg_dump备份，未声称还原演练通过。

## D32 新账号练习历史隔离与变式复测
新练习视图只查询User ID绑定的`practice_actions_v04`/`review_states_v04`，不按可重用用户名展示旧反馈；原`practice_attempts`保留待安全归属迁移。到期复测只选择同topic不同qid，服务端重验到期和独立性；这不解决Hub用户名、Notebook目录或Token复用问题。

## D33 提交快照使用Portal独占只读卷，Portal永不执行Notebook
作业/考试提交只作为“证据快照”保存：随机快照ID目录、文件`0440`/目录`0550`、`manifest.json`记录SHA256，Portal不执行也不导入学生代码，避免在Portal进程内运行不可信Python。旧版本不可覆盖（数据库唯一约束+写后chmod+同名文件拒绝），因此清理旧快照需先`chmod`；尚无保留/配额自动回收策略。文件读取一律经服务端角色与归属校验并`safe_file`校验路径。

## D34 180分钟模拟考试暂只开放“练习模拟模式”
计时保存在服务端数据库（`started_at/deadline_at`，固定180分钟），Portal重启不重置，提交时服务端重新校验；浏览器倒计时只是展示。但因没有每场隔离工作目录、无idle-culler豁免、不自动抓取Jupyter最新保存文件、材料来自已发布公开课程，UI与文档必须称“练习模拟”，不得宣称正式/保密考试；正式考试需先补齐隔离、审计、网络与会话控制验收。

## D35 时间统一存UTC，界面按教学时区显示
数据库、快照清单与Hub时间戳一律存UTC；Portal在渲染时用`TEACHING_TIMEZONE`（默认`Asia/Shanghai`）显式转换，并让教师输入按该时区解析后再转UTC。不依赖容器`TZ`环境变量，也不把本地时间写入数据库，避免Portal/Postgres/Hub时区不一致造成计时错误。180分钟模拟只允许“开始后180分钟”，禁止同时设置固定截止时间，防止两套计时语义混用。

## D36 外部IDE连接复用JupyterHub原生Token
学生从自己电脑的VS Code/PyCharm/REST连自己的Notebook时，使用JupyterHub在`/hub/token`自行签发与撤销的API Token。不新建账号体系、不加JWT/Redis/数据表、不新增服务；Portal只增加一个`/internal/notebook-auth`认证端点与规则模块，nginx把`/user/`和`/hub/api/`的认证子请求指向它。理由：Hub已具备Token签发、scope/RBAC、过期与撤销能力，再造一套认证会带来第二套口令与同步问题。

## D37 Hub用客户端自己的Token自证身份，Portal只叠加平台规则且fail-closed
Portal不代持管理员Token去“查别人”，而是用客户端出示的Token调用`GET {HUB_API_URL}/user`，Hub因此只能看见调用者自己的身份；随后Portal只补Hub不可能知道的规则：账号存在且启用、已改初始密码、允许外部IDE、只能访问本人服务器。Hub不可达返回`503 HUB_UNAVAILABLE`，未知Token返回`401`，绝不降级为匿名放行。`HUB_API_URL`是docker内网地址，学生容器不可达。

## D38 一律拒绝URL中的Token并在各级日志遮蔽
JupyterHub 6本身拒绝`?token=`访问`/hub/api/`，而URL会写进nginx、Hub、Portal每一层访问日志。平台因此把URL Token判为`401 URL_TOKEN_DENIED`，只接受`Authorization: token|Bearer|jupyter`（及legacy `Access-Token`）；`log_format gateway`将含`token=`的查询串替换为ASCII标记`token=[hidden]`（nginx会把非ASCII转义，故标记必须ASCII），集成测试断言三处日志均无Token明文。

## D39 auth_request只能返回2xx/401/403/503；`/internal/*`豁免改密重定向
nginx的`auth_request`把子请求的3xx当作错误（日志`auth request unexpected status: 303`→学生看到HTTP 500）。因此Portal的改密/失效重定向中间件对`/internal/`前缀豁免（`PASSWORD_GATE_PREFIXES`），由`/internal/notebook-auth`自己给出401/403/503与`X-Auth-Reason`，nginx再用`@auth_unauthenticated`/`@auth_forbidden`/`@portal_login`把浏览器重定向到登录页或`/password`（`PASSWORD_GATE`时）。学生浏览器由此仍能正确落到改密页，而IDE客户端拿到的是JSON错误而不是HTML登录页。

## D40 IDE Token边界：本人、可读自己、可启停自己容器、不得铸Token
Token可读取自己的身份/服务器列表，可`POST/DELETE /hub/api/users/<本人>/server`（等同JupyterLab的Stop My Server，也是VS Code/PyCharm所需），但不能`POST /tokens`（防止被窃Token自我扩权或续期），不能读写他人路径（`CROSS_USER`/`SCOPE_DENIED`），管理员Token全拒（`ADMIN_TOKEN`；本部署Hub无admin角色账号，端到端NOT RUN）。身份查询按`sha256(Token)`缓存5秒、上限512条，用于吸收一次页面加载的十几次子请求，同时把撤销窗口压到≤5秒。

## D41 IDE_ENABLED是考试开关，只断Token通道
`IDE_ENABLED=0`（docker compose环境变量，默认1）让所有Token请求返`403 IDE_DISABLED`，浏览器会话路径完全不变（手工探针：Token 403而`/user/…/lab`与`/student/`仍200）。正式模拟考试期间由教师关闭；尚无教师界面开关与自动化测试。收卷语义不变，仍以JupyterLab内保存的笔记本为准（见D34）。

## D42 资源快照发布必须线程安全且不阻断spawn
`_persist_resource_snapshot`原用`latest.json.<pid>.tmp`，但`_pre_spawn`在多个spawn线程内并发调用（同PID），两线程争用同一临时文件导致`os.replace`抛`FileNotFoundError`并使该次spawn失败。改为`threading.Lock`+`tempfile.mkstemp`唯一临时文件+原子改名，且`OSError`仅告警：教师看板可以陈旧，但不能因为写指标失败而拒绝学生启动。

## D43 UI 改版只做“标记+普通CSS”，样式必须由 Portal 自己挂载并带版本戳
学生端一直“像纯文字页面”的真因是 `main.py` 没有 `app.mount("/static", StaticFiles(...))`，`/static/app.css` 长期 404。本轮补挂载并把 `app.css` 的 mtime 作为查询串版本（`?v=<mtime>`）注入模板全局，学生刷新即取新样式，不需要手工清缓存，也不引入 CDN。界面本身只用 Jinja 标记 + 一个 `app.css`（CSS 变量、flex/grid、pill、表格斑马纹、`.fields` 表单网格），不加 JS 框架、不加构建步骤、不引外部字体/图标；保留的两个脚本仍是原有的考试倒计时与删账号确认。

## D44 界面测试断言“文案与列序”，不把标签排版当契约
集成测试靠中文文案（如“待完成”“已交卷”“宿主机与Notebook资源状态”“在线专项练习（285 题）”）和列内数值判定页面正确，这轮改版因此能有效挡住错误（例如错题本模板写错上下文变量名）。但 `test_course_materials` 里一处按整行标签排版匹配的正则属于把排版当契约，改版必碎，已改为按列序匹配且数值断言不变；同时模板刻意保留 `<li><span>文件名`、`参考答案：</b><code>`、`<h2>题目号 ·` 这类被解析的紧邻写法。今后新增断言应匹配文案/数值/列序，避免匹配具体 class 与缩进。

## D45 在线专项练习采用格式容错文本匹配（V0.5反馈）
`/practice`不要求空格/标点/换行与答案字面完全一致：比较时统一Unicode兼容字符，输出题忽略空白和标点，只要求词元/数字顺序一致；不做错别字/编辑距离猜测。blank代码题优先AST结构相等，避免有效Python代码仅因格式差异判错；若双方均可解析但操作符/结构不同则判错，AST失败时再走容错文本比较。所有处理只tokenize/parse，绝不执行学生输入。Notebook rubric仍由独立AST-only worker评分。

## D46 V0.6课程草稿与生产挂载隔离
V0.6开发期间生产保持不变；由于`curriculum/`是Portal/Hub的bind mount，普通草稿只放在顶层`staging/v06/`和独立`published=false` staging manifest。不得覆盖旧Day01–19 release或直接改学生Notebook。只有教师明确授权时才做单独版本化manifest增量；正式课程仍须先完成教师审核与质量门，内容测试从staging只读挂到隔离Notebook容器。

## D47 Day00只允许UNVERIFIED无评分预览发布
2026-11-30用户明确要求部署后，允许把Day00 A/B/C作为有限预览追加到生产manifest；仅当清单明确标记quality gate `UNVERIFIED`、文案声明无自动成绩/掌握度、旧release不覆盖、教师review仍pending时执行。此预览不是V0.6或正式课程验收，不能隐式授权其他V0.6功能/数据库/worker部署。Seeder采用既有add-only策略，发布会在学生下次登录时复制新文件；回滚撤回manifest但不删除任何学生目录已有副本。

## D48 Day00预览使用独立V3修正示例文件覆盖风险
早期Day00 V2演示曾用`Path.write_text`重写同名样例CSV；为避免学生修改样例文件后重跑被覆盖，V2已从manifest撤回但release/潜在个人副本保留。当前V3改用随release下发的示例CSV只读导入，并用`Path.open('x')`独占创建输出，文件存在则保留。V3放在独立`Day00_V3`目的路径，不覆盖V2/旧课程；下发过程仍add-only。禁止批量清理V2学生副本。

## D49 JupyterHub浏览器链接：用户服务器在`/user/`，`/hub/`只作控制面
浏览器个人Notebook服务器路径是`/user/<username>/...`，不是`/hub/user/<username>/...`。Hub本身的`/hub/`用于控制面API/Token。生成课程、学生工作目录、IDE说明及Notebook评卷链接应统一调用`portal.app.services.notebook_urls`或等效helper；回归测试禁止生成`/hub/user/`。2026-11-30按用户报告以最小Portal overlay修复生产，未重建Hub/Nginx。

## D50 模块一V2暂以九课整合草稿迭代，不发布、不评分
在63本题目逐题审核未完成前，Day01–Day09所有新增/改写内容只进入`staging/v06/module1-autonomy-v2/`独立release set（9 entries均`published=false`）。各课新增无代码骨架独立编程任务，Day02–Day08另有渐进API讲解；现阶段隔离执行只验证教学示例与空白Notebook无错误，不验证未提供的参考答案或学习者解法。教师评分rubric/题目边界/参考答案验证和学生试读未完成；root旧release、生产manifest与学生Home保持不动。课程发布必须逐题审核、完成质量门并获得明确授权，不由staging smoke隐式授权。

## D51 官方样题直接考点只以两份PDF为依据，细分A/B/C/D且允许部分状态
课程标题、教材章节和旧题库topic不能证明是官方直接考点。V0.6专项注册表必须引用学生组/职工组原始PDF页码与要求，区分A直接点、B必要基础、C同类变式、D拓展；未能从原始代码确认的参数标推断/待确认。覆盖率只按已注册、已链接、已验证考点统计；空白Notebooksmoke不等于答案/评分通过。旧release与学生副本不覆盖，所有对齐V2放staging且未经授权不部署。

## D52 交互式课程图表用IPython inline；自动测试通过环境显式选择Agg
课程生成层对旧`matplotlib.use('Agg')`模板在Notebook输出中改为IPython inline；测试/无头执行设置`MPLBACKEND=Agg AI_CONTEST_HEADLESS_TEST=1`以跳过inline切换。旧published release不覆盖，逐版本stage overlay标`published=false`。验收分两层：Kernel输出必须含有效`image/png` MIME，JupyterLab前端还须实际见到非空图片节点；只过MIME不能代替浏览器验收。

## D53 v0.7首页标题只发布Portal镜像，保留Compose默认tag与回滚
首页版本标识发布时只重建Portal；不触碰curriculum bind mount、数据库、Hub/Nginx/Postgres或学生Home。为不改宿主`.env`，候选镜像`ai-contest-portal:v0.7`retag为Compose当前默认`ai-contest-portal:dev`后仅更新Portal服务；保留部署前镜像rollback tag。生产标题、健康检查与公网HTTP确认后结束发布。

## D54 v0.7.1官方对齐经用户审核后允许add-only发布，质量门仍不冒充PASS
用户明确确认评级审核通过并要求直接发布。将对齐侧车/Portal评级筛选及15个V2 release以独立ID和destination增量发布（manifest 38 published/220 notebooks）；旧release不覆盖，Seeder只在后续正常登录时add-only下发。人工审核授权不等于自动评分/参考解等价性/四人并发PASS，新release的quality gate保持UNVERIFIED；职工组专属题库缺失在UI明确提示，不计入学生组。回滚使用发布前manifest备份并保留所有释放文件和个人目录。

## D55 职工组用独立账号role、课程group标签和Seeder过滤
职工组选手是学习者账号（role=`worker`），与教师role分离。Portal目录及Hub Seeder均按manifest `groups`标签过滤，未标worker的旧release不自动下发给职工账号；不同组直接访问对方课程/练习应拒绝。新建职工组课程保持published=false，直到教师确认PDF逐点映射、课程和评分验收，且用户明确授权Portal+Hub联合部署。官方PDF没有task*.tar时，课程必须说明合成数据/参数推断，不得冒称官方训练资源。

## D56 用户授权发布职工组课程，质量门维持UNVERIFIED
2026-12-01用户明确要求补齐模块三并发布职工组课程。Portal/Hub role-aware过滤与worker release已按授权部署/发布，manifest维持41 published。旧学生release与学生目录保留，Seeder add-only且按role隔离。人工执行验证不等于参考解评分/真实Hub并发或浏览器验收；worker课程质量门仍UNVERIFIED。

## D57 职工组Matplotlib修复必须新release inline+显式show
在工作Notebook导入`matplotlib.pyplot`之前启用IPython inline（测试可用`AI_CONTEST_HEADLESS_TEST=1`跳过），并显式调用`plt.show()`；用image/png MIME测试验证Kernel确实输出。对已交付worker Notebook保持add-only：建立新release/destination，撤下旧版课程链接但不改写/删除v1或个人文件；Seeder只向worker账号投递V2。

## D58 Module1旧版本以目录撤下而非物理覆盖
用户授权学生组/职工组Module1 V2 inline替代旧课程目录。将匹配V1/非inline考点目录标为`published=false`，发布或保留V2 inline在新destination；现有个人Home文件、答题记录、旧release与回滚文件一律保留。对学生组当前活跃账号只用Seeder按组add-only补发，不覆盖现有文件。官方53点cell链接同步指向inline样题副本。

## D59 Notebook链接经Hub spawn保证server停止时可打开文件
课程/进度Notebook链接使用`/hub/spawn?next=<same-host /user/...>`；JupyterHub的SpawnHandler已运行时直接跳转，server停止时先spawn再跳转。只修正链接，不由Portal访问或操作学生目录；`/user/`用于实际文件服务，`/hub/`仍为控制面。

## D60 断言检查当前figure必须早于show；release修复采用V3 add-only
涉及`plt.gca()`/图文件的断言必须在`plt.show()`前执行；如果断言依赖之后才计算的数据，保持逻辑依赖并把show移到所有断言之后。已发布release不可改写：Day06/Day09发布V3 inline、将V2撤出当前目录，历史release/个人副本保留；Seeder只补充新目的路径，不覆盖旧文件。静态扫描仅对当前published Module1 release执行，不改写staging/历史副本。

## D61 Notebook线程池必须受控，处理Jupyter空白页不强杀服务器
Notebook进程受每容器PIDs限制512。stu03因多个Python/BLAS线程耗尽出现`RuntimeError: can't start new thread`，造成Contents API 500/空白页面。为保护未保存内核状态，不直接重启/杀死用户服务器；可对单个故障容器做临时有界PIDs提升并验证API恢复，长期通过Hub spawn给BLAS/OpenMP数值线程池设为1，保持新容器PIDs限制512。用户保存后再自行重启，使配置生效。

## D62 Portal logout停止本人server的初版尝试（被D63取代）
v0.7.7尝试由Portal服务端转发浏览器Hub cookie/XSRF调用Hub API。JupyterHub cookie可能限制在`/hub/`路径，不保证随Portal `/logout`请求发送；该方式不作为可靠停服保证，相关版本记录见`reports/v077/logout_stop_server.md`。

## D63 Portal logout通过窄权限Hub内部stop-self路由
v0.7.8由Portal向Hub内部`/hub/internal/portal-stop-server`发POST，带Portal/Hub共享`INTERNAL_TOKEN`和仅从签名Portal session取出的username。Hub handler校验internal token、用户名，且只停止该用户默认server；不提供通用Hub API代理、不用admin token。portal logout等待有限时间、失败仍清Portal会话；UI提示先保存，工作目录不删除。需持续保留真实Hub账号端到端验收未完成的标记。

## D64 职工组ZIP按组增量导入，答案表与运行输出不随包发布
用户提供的ZIP可作为职工组选手训练课程来源；只迁移Notebook、任务数据、任务书PDF及辅助指南，并将宿主绝对路径改为学生工作目录相对路径。预存outputs不下发，包含逐空答案的速查表保留在gitignored teacher_resources，不复制进学生Home。三模块使用独立release/destination、`groups=['worker']`、Seeder add-only；旧release/个人文件不覆盖。官方task*.tar缺失时须继续标注这是重建训练包，grader/答案验收不得冒称PASS。

## D65 教师练习包独立存储、按组补发
Portal 通过认证/CSRF 校验后流式接收 ZIP，仅解包不执行，使用独立发布卷，只读挂载给 Hub。发布以原子重命名提交。Hub 以当前认证组别匹配并流式复制到独立目标目录，不覆盖个人文件。入口限制 512 MiB，不放大全站上传额度。

## D66 按名称下发与删除练习包
新版练习包直接创建工作目录下的同名目录；不同来源的同名目录不合并，已删除包名称不复用。删除移除发布源、不操作个人文件；Hub 和 Portal 通过发布记录锁避免下发中删除。旧包路径不迁移。

## D67 Hub 工作目录先同步门户身份再启动
Notebook 链接经 `/hub/login` 绑定认证网关身份，再进入实名 `/hub/spawn/<username>`。门户登录与退出按 `/hub/`、`/user/<username>/` 等路径清理 Cookie；不关停他人的服务，也不跨账号复用工作目录。
