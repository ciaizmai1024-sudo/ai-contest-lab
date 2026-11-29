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

## 2026-11-29 生产增量更新：专项练习格式容错判分

本次只部署用户刚要求的`/practice`评分行为修正，**没有把当前开发分支的40实验、Mastery、Notebook评卷worker/每日看板或其他未完成内容带入生产**。新镜像以既有生产Portal `sha256:d3f452c48d5bc813cb18714d44d6118d35ca41ae6dbdfee292423b86e4891680`为base，只替换生产`main.py`中的`grade()`调用并增加`services/grading.py`；没有带入开发版整份Portal代码。

### 备份 / 镜像
- PostgreSQL备份：`data/backups/portal_pre_practice_tolerant_20261129T162507Z.dump`，117936字节，权限0600；SHA256 `eb2a23501cf821f487044104168c0b01f9697b243258300541181bc94c1ef9bb`。
- `pg_restore --list`成功，可读取78个TOC条目；没有执行数据库恢复演练。本补丁无schema/data迁移。
- 部署前旧镜像保存为`ai-contest-portal:rollback-practice-20261129T162507Z`，Image ID仍为生产旧镜像`sha256:d3f452c48d5bc813cb18714d44d6118d35ca41ae6dbdfee292423b86e4891680`。
- 新镜像：`ai-contest-portal:practice-tolerant-20261129T162432Z` / `ai-contest-portal:dev`，Image ID `sha256:b8a5b5b34c05413ea14bf825b7028a161c87ea557fdb7f298484b3d05e94a205`。

### 更新方式与影响
- `docker compose up -d --no-deps --no-build portal`仅重建Portal。Compose顺带创建了空卷`ai-contest-lab_grading_snapshots`；没有启动Notebook grader。
- JupyterHub、nginx、PostgreSQL容器未重启，`nb-stu03`仍运行。数据库无迁移、学生目录未改动。
- 只读生产 smoke：Portal healthy；本机/公网`/healthz`均200；公网登录页200；匿名`/materials/`和`/practice/`按既有权限跳转303。原材料/PDF/Notebook/8个NumPy实验管理员只读HTTP smoke PASS。
- 在实际生产Portal容器中只调用`main.grade()`的内存样例：输出空格/标点容错且保持内容/数字顺序；blank代码接受格式等价AST、拒绝不同运算符；不写数据库、不执行答案。PASS。

### 回滚

```bash
cd /home/wubin/github/ai-contest-lab
sg docker -c "docker tag ai-contest-portal:rollback-practice-20261129T162507Z ai-contest-portal:dev && docker compose up -d --no-deps --no-build portal"
```

回滚后检查Portal healthy和本机/公网healthz 200。无schema迁移，代码回滚不需要恢复数据库；备份仅在数据故障时由管理员按恢复流程处置。
