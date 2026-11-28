# 安全说明 (V0.2)

## 教师答案泄露 (P0)
`teacher_resources/` 在 V0.1 期间被提交到公开仓库 `ciaizmai1024-sudo/ai-contest-lab`。
本轮已 `git rm --cached` 并加入 .gitignore, 但 **Git 历史中仍然存在** (删除当前文件不会消除历史)。

处理选项 (需管理员决定, 未擅自改写历史):
1. 把 GitHub 仓库改为私有 (最简单, 立即可做)。
2. 保留公开仓库, 用 `git filter-repo --path teacher_resources --invert-paths` 清除历史后强推
   (会改变所有提交哈希, 协作者需重新克隆)。
3. 认为答案泄露可接受 (比赛前学生会看到练习答案), 但 **模拟考试题目必须换题**。

备份/迁移: `tools/teacher_backup.sh <备份目录> [--push <私有仓库URL>]`。

## 已泄露的凭证 (建议轮换)
- 早期学生/测试默认口令曾以明文写入PROGRESS.md/KNOWN_ISSUES.md及公开Git历史；本文档现已去除明文，但历史仍可能包含该值。管理员必须确认所有相关账号的实际凭证已轮换；Agent未更改真实账号。
- `admin` 口令保存在 `data/secrets/initial_admin.txt` (未进入 Git), 但它属于初始口令, 建议首次登录后立即修改。
- `.env` 中的 GATEWAY_TOKEN / INTERNAL_TOKEN / PROXY_AUTH_TOKEN / PORTAL_SECRET_KEY / POSTGRES_PASSWORD / JUPYTERHUB_CRYPT_KEY 均在 .gitignore 内, **未泄露**。
- 测试日志 (reports/*.log) 只含测试账号与占位口令 (Test-pass-2026 等), 不含真实令牌。

## 会话与身份 (V0.2 已实施)
- 门户会话带账号 `session_nonce`; 改密、重置、禁用、角色/GPU 变更都会轮换 nonce → 旧 Cookie 立即失效 (Hub 也需要每次通过门户校验)。
- 未修改初始密码的学生: 门户所有页面与实验环境 (Hub) 都被拦住, 必须先在 /password 改密。
- nginx 只使用门户 auth_request 返回的身份; 客户端自带的 `X-Remote-User / X-Portal-Role / X-Portal-GPU / X-Gateway-Token` 全部被覆盖或清空。
- 公网只有 VPS 终结 TLS, 并由 VPS 注入 `X-Public-Scheme: https`; 门户据此给 Cookie 加 `Secure`。局域网仍是 http, 不受影响。
- 公网 80 由 VPS 直接 301 到 https, 因此不存在公网 HTTP 登录。

## V0.3 follow-up (2026-11-28)
No repo visibility change, Git-history rewrite or credential rotation was performed without admin approval. New teacher material remains under ignored `teacher_resources/`; student Module2 learning state_dicts are intentionally part of the published training resource. See `reports/v03/security_regression.md` for current statuses. UUID migration and strict notebook network separation are still open.

## V0.4 作业/模拟考试提交（本轮）
- 上传文件只作为证据快照保存：Portal不执行、不导入学生`.ipynb`代码，也不把提交文件挂载进任何Notebook容器；存储位于Portal独占volume `ai-contest-lab_assignment_files`（`/srv/portal/assignment_files`）。
- 校验：扩展名白名单、图片魔数与PNG像素上限、Notebook必须是nbformat 4的合法JSON且单元格≤5000；单文件25MiB、单次50MiB、每用户500MiB，避免学生用超大上传压垮宿主磁盘。
- 完整性：每次提交随机快照ID目录+`manifest.json`（SHA256/大小/MIME/原名），目录`0550`、文件`0440`；后续提交只能新增版本，不能覆盖旧快照。`python -m app.cli verify-assignments`重算哈希并比对，异常返非0。
- 访问控制：学生只读取自己的提交（HTTP测试确认第二个学生404）；教师只读取/导出自己布置的作业，管理员可全部；文件读取经服务端归属校验+文件名正则+路径校验，响应`nosniff`、`no-store`。CSV导出对`= + - @ Tab CR`开头单元格加`'`前缀防公式注入。
- **考试安全边界**：180分钟`practice_exam`的deadline由Portal服务端保存与校验（重启不重置），但学生Notebook工作目录未做每场隔离、无考试专用网络/进程限制、idle-culler不豁免、且不自动抓取Jupyter最新保存文件；因此只能作为练习模拟，不能当作正式保密考试。评分必须结合快照SHA256、提交时间、截图与教师人工核验。

## V0.4 外部 IDE 连接（JupyterHub 原生 Token）
- 不新建第二套身份：Token 由 JupyterHub 自己在 `/hub/token` 签发与撤销，Portal 不加表、不加 Redis/JWT、不新增服务。Portal 用**客户端自己的 Token** 调 `GET /hub/api/user` 问 Hub「这是谁的」，不代持管理员 Token，也不保存 Token 明文（只把 `sha256(Token)` 作为 5 秒缓存键）。
- 网关不再“Hub API 开放”：`/hub/api/` 与 `/user/` 都必须过 Portal 的 `/internal/notebook-auth`，因此账号被禁用/重置/未改密后，旧 Token 最迟 5 秒内不可用（缓存窗口已在文档中公开）。
- 最小权限由 Hub + Portal 双层固定：Token 只能看自己的身份/服务器列表，可启停**自己**的容器，但不能铸新 Token（`tokens` 写拒绝）、不能访问别人路径（`CROSS_USER`/`SCOPE_DENIED`）、管理员 Token 全拒。Hub 自己的 scope 仍然在第二层生效；本部署 Hub 内无 `admin` 角色账号，`ADMIN_TOKEN` 属防御规则（端到端 NOT RUN）。
- Token 不进入日志：带 `token=` 的查询串在 nginx `log_format gateway` 里被整体替为 `token=[hidden]`；集成测试对 nginx/Hub/Portal 三处日志断言无明文。URL 里的 Token 一律 `401 URL_TOKEN_DENIED`（JupyterHub 6 自己也拒绝），避免编辑器把凭据拼到地址上。
- 失败不“降级为匿名”：Hub 不可达时返回 `503 HUB_UNAVAILABLE` 而不是放行；Token 未知返回 `401` JSON（IDE 不会把 HTML 登录页误认为连接成功）。
- 可一键关闭：`IDE_ENABLED=0` 只断 Token 通道，浏览器会话不变（手工探针实测：Token 403 `IDE_DISABLED`，同一会话 `/user/…/lab`、`/student/` 均 200）。正式模拟考试期间需人工设置，尚无教师界面开关。
- **未验证**：真实 VS Code / PyCharm 客户端未实测（宿主未安装，记 NOT RUN）。Token 泄露仍等同密码泄露：平台无法列出“哪个 Token 在用”，只能学生在 `/hub/token` 撤销 + 网关日志 `user=/deny=` 与 `ide_denied` 审计事后排查。

## 浏览器静态资源（V0.4 界面改版）
所有浏览器资源都由 Portal 自己的 `StaticFiles` 挂载提供（目前只有 `/static/app.css` 与模板里的内联
data-URI SVG 图标），不使用 CDN、外链字体或第三方图标，学生浏览器不会把访问信息交给外部域。
挂载点只暴露 `portal/app/static` 下的文件：`/static/` 无目录列表（404），`/static/../x` 规范化后 404，
不存在穿越读取。样式表在网关的改密闸门里属豁免前缀 `/static/`（见 D39），未登录学生在登录页也需要它；
该目录内只放可公开的样式与图标，不得放入课件、答案或任何私有材料。
