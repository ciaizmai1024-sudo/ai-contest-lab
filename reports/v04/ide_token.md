# V0.4 外部 IDE 连接（JupyterHub 原生 Token）验收报告

日期：2026-11-28/29（UTC 时间戳见下）。范围：让学生从自己电脑上的 VS Code / PyCharm Professional /
REST 客户端连接自己的 Notebook 服务器，复用平台账号认证，不新建账号、不新建认证服务、不加数据库表。

## 实现结构（三方各自负责什么）

- **nginx（网关）**：`/user/` 与 `/hub/api/` 的认证子请求改走 `/_notebook_auth`，把客户端出示的
  凭据（`Authorization`/`Access-Token`）和原始请求（`X-Original-Path=$request_uri`、`X-Original-Method`）
  转给 Portal；Hub API 与 Notebook 位置上清除客户端伪造的 `X-Remote-User`/`X-Portal-*`；
  访问日志格式 `gateway` 把带 `token=` 的查询串整体替换为 `token=[hidden]`，并记录
  `user=<认证用户> deny=<拒绝原因>`。
- **Portal（`/internal/notebook-auth` + `portal/app/services/ide_auth.py`）**：用**客户端自己的 Token**
  调 `GET http://jupyterhub:8000/hub/api/user` 询问 Hub「这是谁的 Token」，不代持管理员 Token；
  得到身份后只叠加 Hub 不可能知道的平台规则：账号存在且启用、已改过初始密码、允许外部 IDE、
  只能访问本人服务器、管理员 Token 一律拒绝、URL 里的 Token 一律拒绝。Hub 不可达时 fail-closed（503）。
  身份查询结果按 `sha256(Token)` 缓存 5 秒（上限 512 条），Portal 不保存 Token 明文。
- **JupyterHub**：仍然自己决定 Token 的 scope/RBAC；`/hub/token` 是唯一的 Token 生成与撤销入口。
  本部署中 Hub 内没有 `admin` 角色账号（CLI 为 `admin` 账号铸的 Token 也是 `roles=['user']`），
  `ADMIN_TOKEN` 属于防御性规则。

## 验收矩阵

| # | 验收项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 学生自行生成 Token 后读写自己的服务器（Contents API PUT/GET） | PASS | `tests/integration/test_ide_token.py::test_native_token_reaches_own_server_only` 步骤 6（`PUT ide_probe.py` 201、GET 200） |
| 2 | 复用平台账号，不新建账号/密码/数据表 | PASS | Token 由 Hub 为 Portal 已下发账号签发；本轮无新表、无 Alembic 变更；`git diff` 仅 `portal/`、`config/nginx/`、`docker-compose.yml`、`.env.example`、`hub/jupyterhub_config.py` |
| 3 | Portal 不显示、不保存 Token 明文 | PASS | 教程页只渲染服务器地址；审计只记 `reason`+路径；集成测试断言 nginx/Hub/Portal 三处日志中均无该 Token 明文（`assertNotIn(token)`） |
| 4 | Token 可访问自己的服务器，含 WebSocket（kernel channels） | PASS | 同一测试步骤 8（`POST /api/kernels` 201、`.../channels` 升级 101、`DELETE kernel` 204） |
| 5 | 用别人的用户名（`/user/<别人>/`）被拒 | PASS | 步骤 7：403 + `"reason":"CROSS_USER"`，网关日志 `deny=CROSS_USER` |
| 6 | 无效/已撤销 Token → 401 JSON，而不是 HTML 登录页 | PASS | 步骤 2（伪造 Token 401，响应体不含 `<form`）、步骤 9（Hub 上撤销后立即 401） |
| 7 | 账号被禁用 / 未改初始密码时 Token 立即失效 | PASS | `test_disabled_and_password_gated_accounts_lose_token_access`：`ACCOUNT_DISABLED`、`PASSWORD_GATE` |
| 8 | URL 里的 Token 被拒（`URL_TOKEN_DENIED`）且各级日志遮蔽 | PASS | 步骤 9：`GET /hub/api/user?token=…` → 401 `URL_TOKEN_DENIED`；日志出现 `?token=[hidden]" 401`，无明文 |
| 9 | 客户端自带 `X-Remote-User`/`X-Portal-Role` 无法伪造身份 | PASS | `test_client_supplied_identity_headers_cannot_forge_anything` |
| 10 | Token 不得生成新 Token（不得自我扩权） | PASS | 单元 `test_token_may_not_mint_tokens_or_write_anywhere_else` + 集成步骤 3（`POST /hub/api/users/<self>/tokens` → 403 `METHOD_DENIED`） |
| 11 | Token 可启动/停止自己的容器，不能启停别人的 | PASS | 集成步骤 3b：`DELETE` 202 后 `/user/<self>/api/status` 不再 200；`POST` 202 后浏览器轮询重新可用；`DELETE /hub/api/users/<别人>/server` → 403 `SCOPE_DENIED` |
| 12 | 访问他人 Hub API（`/hub/api/users/<别人>`）被拒 | PASS | 集成步骤 4（403 `SCOPE_DENIED`） |
| 13 | 管理员 Token 拒绝连外部 IDE | 单元 PASS / 端到端 NOT RUN | 单元 `test_admin_token_rejected`；本部署 Hub 中不存在 admin 角色 Token（CLI 为 `admin` 账号铸的 Token `admin=false`、`roles=['user']`），端到端无法构造真实管理员 Token |
| 14 | `IDE_ENABLED=0`（模拟考试开关）：Token 关闭、浏览器不受影响 | PASS（手工探针，非自动化） | 账号 `ideflag2`：开=Token 200；`IDE_ENABLED=0 docker compose up -d portal` 后 Token 403 `IDE_DISABLED`，同一浏览器 `/user/…/lab` 200、`/user/…/api/contents` 200、`/student/` 200；恢复默认后 Token 再 200 |
| 15 | 学生教程页 `/student/connect` 显示本人地址与编辑器步骤 | PASS（手工探针） | 账号 `idepage1`：200，含 `http://127.0.0.1/user/idepage1/`、VS Code `Specify Jupyter Server`、PyCharm `Configure server` 文案 |
| 16 | 真实 VS Code（Jupyter 扩展）连接 | **NOT RUN** | 本机未安装 VS Code/Jupyter 客户端；只有与 VS Code 请求方式一致的 REST/WebSocket 自动化 |
| 17 | 真实 PyCharm Professional 连接 | **NOT RUN** | 本机未安装 PyCharm；需持证用户在学生电脑上按 `docs/IDE连接教程.md` 实测 |
| 18 | 撤销后新连接立即被拒（缓存窗口 ≤5s） | PASS | 集成步骤 9：Hub 撤销后下一次请求即 401（代码中 `CACHE_TTL = 5.0` 已在文档中作为最坏窗口说明） |
| 19 | 不新增服务、不加 Redis/表/JWT | PASS | 仅新增 `portal/app/services/ide_auth.py`、`/internal/notebook-auth`、nginx 子请求位置；Postgres 表数未变（`users` 视图查询计数不变） |

## 回归与其余测试（本轮实际执行）

- PASS：`python3 -m unittest discover -s tests/unit` **54 项**（其中 `tests/unit/test_ide_auth.py` 20 项：
  Authorization/Bearer/legacy 头解析、URL Token 识别、Token 形状、Hub fail-closed、
  禁用/未改密、管理员 Token、本人/他人路径、启停自己容器、不得铸 Token、5 秒缓存）。
- PASS：`tests/integration/test_ide_token.py` **3 项**（真实 nginx→Portal→Hub→Notebook 全链路）。
- PASS（回归）：`test_phase1` 14、`test_session_security` 8、`test_gateway_security` 6、
  `test_locale` 5、`test_admin_accounts` 14、`test_releases` 6、`test_practice` 11、
  `test_course_materials` 4、`test_course_day` 6。
- FAIL/BLOCKED：`test_unified_env` 中 `test_04/05/06`（GPU 相关 3 项）仍因宿主 RTX3080 被
  `/home/wubin/Strata/engine/strata` 占用 11794MiB（可用 16MiB < 2048MiB 门槛）被准入降级为 CPU；
  其余 4 项 PASS。未停止其他项目进程，见 KNOWN_ISSUES #45。

## 顺带修复（不属于 IDE 功能，但影响启动稳定性）

`hub/jupyterhub_config.py::_persist_resource_snapshot` 之前用 `latest.json.<pid>.tmp`，但
`_pre_spawn` 是在多个 spawn 线程里并发调用（同进程同 PID），两个线程会争用同一个临时文件名，
后完成的 `os.replace` 抛 `FileNotFoundError` 并使该次 spawn 失败（Hub 日志可见 traceback）。
现改为 `_STATUS_LOCK` + `tempfile.mkstemp` 唯一临时文件 + 原子改名，且 `OSError` 只告警、
不阻断 spawn。修复后 Hub 日志中不再出现该 traceback（本轮复现并确认）。

## 已知边界（不得夸大）

1. 真实 IDE 客户端未实测（见 #16/#17），因此"VS Code/PyCharm 可用"只能记 NOT RUN。
2. 身份查询有 5 秒缓存：撤销 Token、禁用账号最迟 5 秒生效，不是瞬时。
3. Token 一旦泄露等同密码：平台不保存明文，无法查询"哪个 Token 还在生效"，只能让学生在
   `/hub/token` 撤销；Portal 也没有 Token 使用情况的独立看板（只有网关访问日志与 `ide_denied` 审计）。
4. 正式模拟考试期间需人工把 `IDE_ENABLED=0` 重建 Portal；这一步尚未做自动化测试，也没有教师界面开关。
5. 考试收卷仍以 JupyterLab 内保存的笔记本为准（见 D34），IDE 连接不改变考试语义。
