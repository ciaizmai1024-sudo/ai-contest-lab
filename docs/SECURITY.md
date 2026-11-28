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
- 学生与测试口令 `asdfzxcv` 出现在 PROGRESS.md / KNOWN_ISSUES.md 中, 且 `stu01` 当前仍使用该口令 → 建议立即修改 (stu01/stu02)。
- `admin` 口令保存在 `data/secrets/initial_admin.txt` (未进入 Git), 但它属于初始口令, 建议首次登录后立即修改。
- `.env` 中的 GATEWAY_TOKEN / INTERNAL_TOKEN / PROXY_AUTH_TOKEN / PORTAL_SECRET_KEY / POSTGRES_PASSWORD / JUPYTERHUB_CRYPT_KEY 均在 .gitignore 内, **未泄露**。
- 测试日志 (reports/*.log) 只含测试账号与占位口令 (Test-pass-2026 等), 不含真实令牌。

## 会话与身份 (V0.2 已实施)
- 门户会话带账号 `session_nonce`; 改密、重置、禁用、角色/GPU 变更都会轮换 nonce → 旧 Cookie 立即失效 (Hub 也需要每次通过门户校验)。
- 未修改初始密码的学生: 门户所有页面与实验环境 (Hub) 都被拦住, 必须先在 /password 改密。
- nginx 只使用门户 auth_request 返回的身份; 客户端自带的 `X-Remote-User / X-Portal-Role / X-Portal-GPU / X-Gateway-Token` 全部被覆盖或清空。
- 公网只有 VPS 终结 TLS, 并由 VPS 注入 `X-Public-Scheme: https`; 门户据此给 Cookie 加 `Secure`。局域网仍是 http, 不受影响。
- 公网 80 由 VPS 直接 301 到 https, 因此不存在公网 HTTP 登录。
