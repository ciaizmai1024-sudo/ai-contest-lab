# V0.5 Portal生产更新验收（2026-11-29）

用户明确要求更新生产环境后，先以一次性隔离Compose（独立Postgres目录/secret/network/volume/镜像、只启动Postgres+Portal）完成代码测试。然后在生产更新前完成数据库和旧镜像备份。

## 备份与回滚锚点

- DB dump：`data/backups/portal_pre_v05_materials_20261129_025528.dump`，115KiB，0600。
- SHA256：`7185715a9ae3c08e37c4e8ce70be55b228a2a63683a137db85a4a77108b7ba95`。
- `pg_restore --list`可读89项；**没有**在隔离PostgreSQL里实际restore。
- 旧Portal镜像已额外标记：`ai-contest-portal:rollback-v05-20261129_025528`，Image ID `sha256:963d8beca55088b44c647e7d5ad2ea878ba8b4a7bb2a79956090305c2d3bb13a`。
- 新镜像ID：`sha256:d3f452c48d5bc813cb18714d44d6118d35ca41ae6dbdfee292423b86e4891680`。

## 更新步骤与影响

1. `docker compose build portal`（生产容器未停止；构建完成）。
2. `docker compose up -d --no-deps portal`，仅重建Portal容器；没有应用数据库迁移。
3. Portal重建后健康检查为healthy。
4. 未重启nginx：经Nginx的公网健康检查、静态资产、管理员登录后的新路由均成功，说明网关能连接新Portal实例。
5. JupyterHub/Postgres/nginx未重建；已有`nb-stu03`仍在运行，学生目录未动。Portal登录时按平台原逻辑写入一条正常`login_ok`审计记录，不改账号/课程/成绩。

回滚（需在仓库根，Docker组）：

```bash
sg docker -c "docker tag ai-contest-portal:rollback-v05-20261129_025528 ai-contest-portal:dev && docker compose up -d --no-deps portal"
```

回滚后核验`docker compose ps`Portal healthy、`curl http://127.0.0.1/healthz`为200、`/materials/`匿名303。没有schema迁移，正常代码回滚不需要还原数据库。若检测到数据库数据问题，再由管理员按恢复流程处置（实际restore步骤没有演练，不要盲恢复）。

## 更新后验证

- PASS：Portal新镜像容器状态`running (healthy)`，本机与公网`https://858144.xyz/healthz`均200。
- PASS：生产管理员只读HTTP smoke：`/materials/`、reader PDF页码、PDF下载、Notebook、`/visual-lab/`、8个实验路由及本地CSS/JS均200；匿名materials/visual-lab 303跳登录；公网materials匿名303，公网本地JS 200。
- PASS：Hub、Postgres、nginx原容器保持运行；Hub未重建；`nb-stu03`仍在运行。
- NOT RUN：真实浏览器、桌面/手机截图、4名学生并发、执行判题、Exam/自动收卷、全套V0.4 integration回归。

此次是Portal代码镜像增量更新，不代表V0.5整体验收，也不宣称正式考试安全。
