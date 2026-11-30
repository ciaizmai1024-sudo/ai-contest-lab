# 已知问题

> 维护说明：编号1–36部分为早期历史记录，可能被后续版本解决；每次判断当前状态请以CURRENT_STATUS.md、TEST_REPORT.md末尾的V0.3回归和`reports/v03/acceptance_matrix.md`为准。V0.3新问题/当前阻塞从#40起。

1. **磁盘**: 根分区 457G 已用 95% (剩余约 24G)。GPU 镜像和数据集会挤占空间, 需要扩容或把 DATA_DIR 迁移到其他盘。
2. **Hub 与 Notebook 容器状态不同步**: 若在 Hub 之外停止/删除学生容器, Hub 会在下一次轮询前保持"运行中"记录并返回 503。正常流程经 Hub API 停止则无问题。计划在 Phase 2 增加对账任务。
2b. **已在线 Notebook 与 Hub 重启**: 已通过固定 IP 解决 (D14)。若将来更换网络子网, 需要先停止所有学生 Notebook 再重建网络。
3. **Hub 持有 docker.sock**: DockerSpawner 必需, 等同于宿主 root 权限。Hub 只在内部网络可达, 仅做控制面; 学生代码运行在独立容器内。
4. ~~门户与 Hub 两次登录~~ 已解决 (单点登录, 见 DECISIONS D19): 学生只在门户登录一次。
5. **门户限流为单进程内存计数**: 重启后清零; 当前只跑一个 portal 副本, 可接受。
6. **Hub 状态为 SQLite**: 位于 DATA_DIR/hub。业务数据在 PostgreSQL。
7. **学生容器未限制外网**: 当前 Notebook 使用默认 bridge 网络, 可访问外部网络。离线/网络策略在后续阶段实现。
8. **初始管理员密码**: 保存于 data/secrets/initial_admin.txt, 登录后须立即修改 (当前管理员账号 must_change_password 未强制, 需后续补充)。
9. **测试账号**: stutest_a、stutest_b、stutest_teacher 及 stc* 账号保留在数据库中, 正式使用前需删除。
10. **构建使用宿主机网络**: docker-compose.yml 的 build.network=host, 因为宿主 DNS (systemd-resolved) 对默认 bridge 容器不可达。
11. **学生可自行修改密码**: 教师重置后学生可能改成教师不知道的密码, 这是预期行为; 教师只能再次重置。
12. **GPU 不是显存硬隔离**: RTX 3080 无 MIG。当前仅做并发数量准入; 单个学生可能用满显存并影响同机其他 GPU 学生。
13. **GPU 满时静默回退 CPU**: 学生能继续工作, 但需要在 Notebook 首页明确提示 (目前欢迎页只显示 CPU 模式, 未说明原因)。
14. **idle culler 与考试**: 考试期间未豁免回收。考试前必须修改 IDLE_TIMEOUT 或加入豁免, 这一点在 Phase 5 处理。
15. **pycurl 警告**: idle culler 启动时提示未安装 pycurl, 当前不影响运行 (使用默认 HTTP 客户端)。
16. **旧 CPU 镜像仍被占用**: stutest_a/stutest_b 容器仍基于 ai-contest-notebook-cpu:dev (真实学生在用)。空闲回收生效后可删除该镜像 (释放约1.3G)。
17. **磁盘**: 根分区约 7.5G 剩余 (99%)。统一镜像 10.8G。扩容前不得做大型构建。
18. **JupyterHub 登录页与菜单仍为英文**: JupyterHub 6.2 本身不提供 zh_CN 界面资源。学生入口页 (门户) 为中文, 学生从门户进入 Notebook 后, JupyterLab 界面为中文。登录页保留英文。若要中文化需要自行翻译 Hub 模板。
19. **中文界面未在真实浏览器中截图核对**: 已验证服务端默认语言与翻译包内容, 未做像素级浏览器检查。
20. **已运行的 Notebook 需重启才会应用中文默认值**: 镜像更新后, 新启动的服务器才是中文。仍在运行的旧容器保持英文, 学生保存后停止服务器即可切换。
21. **GPU 权限变更需要重新登录才生效**: 权限在登录时写入 Hub auth_state, 教师修改后学生需要重新登录 (门户会话结束后登录) 才能获得或失去 GPU。
22. **Hub 登出不会结束门户会话**: 点击 Hub 的登出后, 再次打开 /hub/ 会自动重新进入 (门户会话仍有效)。结束全部访问请在门户点击“退出”。
23. **Hub REST API 不经过门户会话校验**: /hub/api/ 仍由 API Token 或 Hub Cookie 保护。登出门户后, 已持有的 Hub API Token 仍然有效, 需要管理员撤销 (后续实现 Token 管理)。
24. **当前账号与早期记录可能变化**: 该条为历史快照，不应据此判断当前账号清单。教师账号需以Portal数据库当前状态为准。
25. **Hub 内部用户记录未清理**: JupyterHub 的 SQLite 中仍保留已删除账号的历史记录。这些记录不含密码, 登录时由门户决定权限, 不影响安全, 但会在 Hub 的用户列表中残留。
26. **历史默认凭证泄露风险**: 早期默认口令曾写入公开Git历史；不要继续使用，管理员仍需确认实际轮换。
27. **admin 原密码无法恢复**: 备份中的哈希与初始文件不符, 说明删除前 admin 已修改密码。当前 admin 密码已重置为随机值 (data/secrets/initial_admin.txt), 请登录后修改。
28. **首次改密码只在登录时强制**: 账号 must_change_password 为真时, 登录后会跳转到修改密码页, 但其它页面仍可直接访问 (未做全站强制)。需要在后续版本统一强制。
29. **删除账号后, 其运行中的 Notebook 不会立即停止**: 门户已阻断该账号访问 (无法再通过 /user/ 或 /hub/ 进入), 但容器要到空闲回收才会停止。需要时由管理员用 Hub API 停止。
30. **删除账号不删除学生工作目录**: data/users/<账号> 保留, 避免误删学生成果。需要彻底清理时由管理员手动处理。
31. **公网入口依赖 frp 隧道与 VPS**: https://858144.xyz 经 frpc (本机) -> frps (VPS) -> VPS nginx。隧道断开或 frpc 进程停止时公网不可用。
32. **公网未加 Secure cookie**: COOKIE_SECURE=0 为局域网 http 保留。若只通过公网使用, 可将其改为 1 (此时局域网 http 无法登录)。
33. **课程覆盖不足**: 当前仅发布 Day01、Day02。Day03–Day09、165 道专项练习、模块一变式与五种版本的完整模拟均未完成, 不能宣称已完成 9 天训练。
34. **限时测试仅为短题组**: Day01、Day02 的 30 分钟测试各 6 空, 未按“60–70 分钟完整模块一”的强度设计。
35. **讲解与练习使用相同 API**: 讲解 Notebook 会演示练习所用的函数名 (例如 df.info()), 这是有意设计, 练习数据与参数不同。若要更强的独立性, 需要在后续课程中改用不同写法。
36. **已登录且未退出的学生**: 新课程在 Hub 登录时下发。若学生一直保持 Hub 登录状态且不重新登录, 需要刷新页面或重新登录后才会出现在目录中。 管理员可运行 backfill 补发所有学生。

## 37. Seaborn 0.13 的 countplot 不支持 multiple='stack'
现象: Day07 第一版用 `sns.countplot(..., multiple='stack')`, 在本机镜像 (seaborn 0.13.2) 报
`AttributeError: Rectangle.set() got an unexpected keyword argument 'multiple'`。
处理: 课程改用 `hue=` 着色对比 + pandas `crosstab(...).plot(kind='bar', stacked=True)` 画堆叠图,
并在讲解页写明版本差异。考试按本机可用写法。

## 38. 泄露检查的"共享教学行"豁免（不是漏检, 是设计）
- `tools/check_notebooks.py`: 同一笔记本内出现 2 次以上的整行（如 `plt.figure(figsize=(6, 3))`、
  `import pandas as pd`）视为共享样板, 不算答案泄露; 报告里写明 "shared boilerplate: N"。
- `tools/check_course_release.py`: 讲解笔记本 (01_) 里出现过的整行, 以及在 2 个以上学生笔记本里
  作为普通代码出现的整行, 视为已公开的教学材料, 不算泄露; 之前编号更早的笔记本里的普通行同样豁免
  （教学顺序在前）。PASS 行会打印豁免数量。
- 真正的"只有答案才有"的整行仍然会被抓 (Day06/Day07/Day08/Day09 都是靠它发现重复答案行的)。

## 39. Hub Seeder 目录描述符泄漏导致 EMFILE (已修复)
现象: 反复登录/下发课程后, Hub 达到 `Too many open files`, SQLite `unable to open database file`, 学生启动 503。
根因: `_seed_one()` 对发布目标目录和子目录逐级 `openat` 后, 未关闭所有目录 fd; 同一个长期运行 Hub 进程最终耗尽 fd。
处理: 显式跟踪每次打开的目录描述符, finally 逆序关闭; `tests/unit/test_seeding_security.py::test_09b_no_descriptor_leak`
重复下发 30 次, fd 增量 <=5 (PASS)。已重建并重启 Hub 镜像。
回归: test_practice 9/9 + 一轮综合回归曾 40/40 PASS。后续另一次综合回归发生 notebook 503 (容器启动期 ECONNREFUSED),
完整回归不稳定; test_unified_env 的 GPU mode-switch 有一项因 GPU slot 已被占用显示 cpu-fallback, 不代表 GPU 不可用。

## 40. Critical root-disk admission now intentionally blocks new Notebook spawns
- Current `/` has ~23.6GB user-available but `f_bavail`-based usage including reserved blocks is 95.38%; configured `DISK_CRITICAL_PERCENT=95`.
- Resource monitor refuses *new* Notebook creation before DockerSpawner; existing servers/files are not terminated. Controlled test account got a Chinese error page and test account was removed.
- Do not override threshold or delete unknown Docker cache/images/volumes. Admin should expand/migrate disk according to `docs/disk_migration_plan.md`. New startup/GPU regression tests are BLOCKED until capacity is remediated.

## 41. Nginx startup retry page and Hub resource refusal page
- Per-user startup `ECONNREFUSED` may occur while Jupyter Server `:8888` is not ready. Nginx `/user/` converts 502/503/504 to Chinese 3s retry page.
- Hub resource admission refusal appears as a Chinese `Notebook没有启动` page. Teacher resource snapshot at `/teacher/resources` is aggregate and may be stale; timestamp must be checked.
- Historical Hub per-user API timeout (120s) was seen once but container was removed at test teardown. One post-ready 40-test suite passed; the current disk gate now blocks later server-start attempts, so this old timeout is not declared fully resolved.

## 42. Bugfix checks no longer run in immutable release directory
`tools/check_bugfix.py` now creates a disposable temporary working directory (copies the course `data/` folder only). This prevents generated checkpoints/images from being written into release trees and invalidating checksums. Day15/Day18 residual generated test artifacts were explicitly removed before rerunning the full gate and republishing.

## 43. PyTorch/OpenCV data and reported performance are synthetic
Module3 lessons and `sample-student-m2-v1` generate their own small images. Module2 report logs record actual CUDA and CPU workflow execution but the generated 4-class icon metrics are not real-weather performance or official competition results.

## 44. 磁盘阈值已按用户要求调整
2026-11-28按用户要求将新Notebook磁盘准入临界值从95%调整为98%，保留90%预警。实测95.64%时新启动和模式切换PASS；此前#40所述95%拒绝属于历史记录。根盘仍接近满额，应及时扩容或迁移。

## 45. `test_unified_env`GPU相关3项FAIL属宿主GPU被占用
2026-11-29运行`tests.integration.test_unified_env`：`test_04/05/06`失败，`nvidia-smi`显示RTX3080被`/home/wubin/Strata/engine/strata`占用11.8GiB、可用显存16MiB（门槛2048MiB）。Hub日志为`device=cpu-fallback reason=GPU可用显存16MB...`，属设计内CPU降级而非调度故障；需在GPU空闲时重跑才能验证GPU模式。未停止其他项目进程。

## 46. 集成测试运行目录与导入
`tests/integration/test_session_security.py`以`import test_phase1`复用登录助手，需在仓库根目录并用`PYTHONPATH=tests/integration`运行；否则`ModuleNotFoundError`。`test_practice`的题库校验器需要仓库根目录（挂载`/work`），在`tests/integration`目录直接跑会因找不到`tools/check_question_bank.py`失败。

## 47. `test_session_security`的首页断言已随V0.4首页更新
原断言“打开 Notebook”是旧首页文案；V0.4首页改为课程表按钮`href="/courses/day01-numpy-v1"`。断言已改为该标记，避免把有意的UI改动误判为回归。

## 48. 作业提交快照只读、无自动保留策略
快照目录写后设为`0550`/文件`0440`，因此删除旧提交需先给目录加写权限；Portal不会自动清理或轮转。当前只有手工卷归档（`data/backups/assignment_files_*.tar`），尚未实现按学期/用户的保留与配额回收策略。`python -m app.cli verify-assignments`可重算SHA256做完整性抽查。

## 49. 集成测试会在Portal数据库留下少量非活动测试账号
`test_unified_env`/`test_phase1`/`test_practice`等套件执行后会残留`itest_*`、`stc*`等非活动账号（本轮实测12→16）。本轮新增的作业/考试测试只删除自己创建的账号、作业、评分与快照目录，未清理其他套件或历史遗留账号，避免误删真实数据。教师练习统计已按`active=true`过滤。

## 50. 外部IDE连接：真实VS Code/PyCharm客户端未实测
本轮自动化只覆盖REST/WebSocket（与VS Code Jupyter扩展请求方式一致）。宿主未安装VS Code/PyCharm，故“真实IDE可用”记NOT RUN，需持证PyCharm学生按`docs/IDE连接教程.md`实测后回报。已知VS Code会把Token放请求头（不受URL Token限制），PyCharm的“测试连接”也只接受请求头方式。

## 51. Token撤销最迟5秒生效，且Portal无法回答“哪个Token还在用”
`ide_auth`按`sha256(Token)`缓存身份5秒（上限512条），用于吸收一次Lab/IDE加载产生的十几次认证子请求；代价是撤销/禁用最迟5秒后才全面生效。Portal不保存Token明文，也没有Token清单看板，事后只能靠nginx访问日志（`user=`/`deny=`、查询串已遮蔽）与`ide_denied`审计排查。见`reports/v04/ide_token.md`。

## 52. 本部署Hub内没有admin角色账号，`ADMIN_TOKEN`规则端到端NOT RUN
用`jupyterhub token admin`为平台admin账号铸造的Token，Hub返回的用户模型是`admin=false, roles=['user']`、scope全部带`!user=admin`。因此`ADMIN_TOKEN`只有单元测试（mock身份admin=true）；无法用真实管理员Token做端到端验证。若将来给教师开通Hub admin角色，需要重测该规则并重新确认IDE只允许本人Token。

## 53. JupyterHub 6.2在慢启动时打印spawn traceback日志噪声
宿主内存紧张时，Hub日志出现`TimeoutError: ... not done after 10s`后跟`asyncio.exceptions.InvalidStateError: Exception is not set.`（JupyterHub内部`spawn_single_user`/`wait_for_shielded`），Notebook随后仍能正常起来并可用（网关用`@notebook_starting`中文重试页兜住502/503/504）。这属Hub自身日志噪声，不是本轮IDE改造引入；已确认与D42修复的资源快照`FileNotFoundError` traceback不同（后者已消失）。

## 54. `IDE_ENABLED=0`目前只有手工验证
关闭/恢复需要`IDE_ENABLED=0 docker compose up -d portal`（或改`.env`后重建），无教师界面开关，也没有把该开关纳入自动化套件。模拟考试前必须人工确认已关闭（Token请求应返403 `IDE_DISABLED`）。

## 55. 界面观感仍未在真实浏览器里核对（且此前无任何视觉回归基线）
本轮把样式真正送达浏览器并重排 19 个模板，但宿主没有 Playwright/Chromium，只能确认 DOM 结构、样式表 200 与逐页冒烟，不能证明“看起来正确”：窄屏/手机断点、emoji 图标在不同系统的显示、CJK 字体下的表格密度都未实测。与 #19 是同一限制，但本轮改动面更大，风险更高：一旦装好浏览器工具，应先给主要页面（学生首页、课程列表/详情、练习、作业、教师账号页）建立截图基线。

## 56. 样式版本戳依赖进程重启
`static_version` 在进程导入时取 `app.css` 的 mtime，改样式后必须重建 Portal 镜像并重启容器才会换版本号；只把 css 拷进运行中的容器不会让浏览器重新取用。样式改动目前也没有 minify/hash 处理（文件约 9.3KB，可接受）。

## 57. V0.5大部分目标尚未实现；已部署的dev/生产验证只覆盖Portal子集
当前提交完成知识点注册表首版、8个NumPy实验和教材中心首版（学生PDF、Notebook下载；隔离Portal HTTP已验收）；不包含其余32实验、渐进训练、判题worker、掌握看板或自动收卷。任务书相关验收仍为PARTIAL/NOT RUN/BLOCKED。已建立隔离Compose项目，只启动独立Postgres+Portal（localhost:18080）验证材料HTTP。随后按用户要求将已测的Portal子集增量部署到生产，部署前备份DB并留旧Portal镜像tag；Hub/nginx/学生容器未重建。仍未启动dev Hub/nginx或做判题/考试/四人全栈测试。数据库备份可在`data/backups/portal_pre_v05_materials_20261129_025528.dump`找到，`pg_restore --list`通过但未实际restore。

## 58. 知识topic映射不是审核过的教学能力表
`curriculum/knowledge/registry.json`由现有285题的97种topic标签生成，覆盖率仅表示题目标签关联（285/285），不能代表“60核心知识点×五级训练”或掌握证据。用户已补充真实学生版教材PDF与10个Notebook；页码已从PDF实际目录入catalog，V0.5材料页只登记学生版。教师答案仍不进Git/学生材料目录；知识目标仍需教师审核，教材关联也不代表已掌握。

## 59. GPU与RAM资源已释放；四人并发仍未测
用户通知GPU释放；`nvidia-smi`在11:03实测RTX3080只使用1MiB、无进程，宿主MemAvailable约57GiB、swap使用265MiB（基线早些时候可用约6GiB）。GPU阻塞解除，但4人端到端并发仍NOT RUN；不可直接对生产Hub进行压力测试，应先搭独立完整栈。

## 60. 40个图解路由已具备，但真实教学/浏览器覆盖仍是部分验收
隔离dev目前有40个experiment id和浏览器本地计算，Node DOM shim覆盖默认值与控件改动，关键计算对照了真实Python库。Playwright/Chromium仅对重点页面做截图和一项Conv2d控件交互，没有逐一真实操作40个实验，也未验证Firefox/Safari/多操作系统。随机森林重要性明确是原理示意，图片预测是模拟得分，Sobel课用连通区域框而非轮廓层级完整实现。生产仍是已部署前8实验版本，剩余32项未部署。

## 61. 掌握看板是可解释估计，不是已审核教研标准
`mastery`基于账号ID、独立提交、不同qid和ReviewState，分数不足样本时隐藏；7个单测及隔离dev中学生/教师HTTP权限验证通过。知识点来自题库97种topic，尚未逐项由教师审定；当前题库很多点没有3个变式，无法达成60点×5级×3种变式。无定制专项布置、7日曲线、考试评分融合。页面尚未部署生产。

## 62. 生产与开发的V0.5状态不同
生产Portal只包含先前已发布的材料中心与前8个NumPy实验；本轮40实验、mastery、AST blank比较、Notebook grader/daily progress只在隔离Compose开发环境验证，未更新生产。Notebook worker目前仅AST-only Day01 4/132，不执行不可信代码。执行判题、考试收卷及逐项回归完成之前，不要把当前工作分支当生产能力。

## 63. 执行型判题与考试自动收卷尚未实现
当前有独立notebook_grader扫描/AST rubric worker和PG job queue，但只覆盖Day01四本Notebook；AST只比较代码结构，没有eval/exec或真实执行型隐藏测试。`/teacher/mastery`一键针对性布置仍缺。现有180分钟作业是学生上传快照，不具备exam独立目录、文件冻结、到期自动抓取、幂等收卷或考试Idle Culler豁免。不要把当前系统用于正式保密考试；只有这些隔离机制在full dev stack测试完成后才能继续部署。

## 64. 公开课程生成器源码含填空参考内容（V0.6审计发现，需管理员处理）
审计检查到Git跟踪的20个`tools/courses/day*.py`生成脚本均含`⟦⦇⦃`教师填空标记及相应完整表达式；这些源码在公开仓库可见。`.gitignore`忽略`teacher_resources/`不能保护已经写进公开生成器的内容。当前V0.6没有新增隐藏评分答案；后续正式隐藏答案/隐藏测试不得放进Git跟踪的生成器或学生镜像。需要管理员决定是否私有仓库/迁移私有rubric/历史清理；未获授权前不改写公开Git历史，也不在此 issue 文本泄露具体答案。

## 65. 已撤回的Day00 V2试运行可能残留在少数学生目录
Day00 V2短暂发布过，V3现已替换并撤回V2 manifest；本轮没有对真实学生Home做批量seed/清理，但不能排除发布窗口内学生登录获得V2。V2演示cell会重写自己的`data/day00_demo_scores.csv`示例文件；若学生已在V2目录修改过该同名文件，先备份/改名再重跑V2。Seeder add-only不会覆盖课程Notebook本体。当前课程目录仅列V3：V3把CSV随release下发只读为输入，并用`open('x')`创建新输出、已存在时不覆盖。禁止为“清理V2”递归删除用户目录。

## 66. 学生“实验环境”链接错误使用`/hub/user/`（2026-11-30已修复）
生产Portal的student home/connect与课程Notebook链接误把JupyterHub控制面前缀`/hub/`拼到个人server URL，Nginx收到`/hub/user/<username>/lab/...`后返回404。正确单用户server入口为根级`/user/<username>/lab/...`。本次以最小Portal image overlay修复所有旧生产页面，并同步修复开发分支`notebook_progress` URL helper。部署后生产管理员只读HTTP smoke和Nginx `/user/...` API200/WebSocket101证据通过；报告问题的学生本人尚未重新点击验证（NOT RUN）。细节/回滚tag见`reports/v06/deployment_smoke.md`。
