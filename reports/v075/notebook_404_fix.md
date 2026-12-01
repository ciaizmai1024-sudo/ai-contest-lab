# V0.7.5 Notebook直链404修复

## 定位

课程文件在worker用户工作目录中存在且属主/权限正确，但该用户当前没有运行中的JupyterHub Notebook server。旧URL直接访问`/user/<username>/lab/tree/...`，没有已注册的user-server路由时可返回Jupyter 404，用户看不到实际已下发文件。

## 修复

Portal Notebook链接改为`/hub/spawn?next=<encoded /user/.../lab/tree/...>`：JupyterHub `/hub/spawn`在server已运行时跳转到目标文件，未运行时启动本人server后再跳转。适用于课程详情、学生工作目录、官方样题cell直达及Notebook进度页面。用户名、相对路径仍经URL编码；`next`保持站内`/user/`路径。无Portal挂载学生数据、无DB迁移。

当前worker账号的Module1 V2文件已存在于其工作目录、可读(uid 1000)；生产检查时未发现对应的worker Notebook容器在运行。Portal v0.7.5已部署，用户从Portal重新打开课程链接会经过Hub spawn。

## 验证

- PASS：URL单测确认spawn query解码后为预期`/user/.../lab/tree/...`路径，官方cell fragment保留。
- PASS：临时Portal/PostgreSQL HTTP smoke验证student及worker课程页返回spawn链接，目标目录与Notebook文件名匹配。
- PASS：host unit 161项，156 PASS、5因host缺SQLAlchemy SKIP；manifest 36 published releases校验通过。
- PASS：Portal v0.7.5 healthy，公网首页与healthz 200。仅Portal重建，Hub/Postgres/Nginx和运行中Notebook未重启。
- NOT RUN：使用该worker真实浏览器会话完成Hub spawn→Notebook打开的端到端确认。若仍404，请从Portal `/courses/`刷新后点当前V2课程的“打开Notebook”，避免复用旧`/user/...`书签。
