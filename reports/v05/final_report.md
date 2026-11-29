# V0.5 阶段性报告（本次Portal功能已部署；V0.5整体未达最终验收）

## 已完成并部署到生产Portal

- 97个现有题库topic知识点ID，285/285原题关联；原题ID/答题记录不变。真实教材章节页码已关联；未推断掌握状态。
- 学生教材中心：两本真实学生版PDF（60页、123页）及10份Notebook；登录后原生PDF阅读/下载、物理页码目录跳转、浏览器本地按用户分隔的阅读页/收藏、Notebook下载。
- 8个NumPy浏览器本地交互实验：shape、切片、axis、reshape、NaN、筛选、argsort、CSV。
- Portal代码镜像已更新；无数据库schema迁移，未重建Hub/nginx，不改学生工作目录；IDE Token代码未动。
- 教师答案文件未进入Git/catalog/Portal学生下载接口；源PDF由`.gitignore`排除。

完整部署检查与回滚命令另见 `reports/v05/deployment_smoke.md`。

## 部署前备份与回滚锚点

- PostgreSQL：`data/backups/portal_pre_v05_materials_20261129_025528.dump`，115KiB，权限0600，SHA256 `7185715a9ae3c08e37c4e8ce70be55b228a2a63683a137db85a4a77108b7ba95`。`pg_restore --list`读出89行目录项；**未做实际恢复演练**。没有应用DB迁移。
- 旧Portal镜像已保留tag `ai-contest-portal:rollback-v05-20261129_025528`，旧Image ID `sha256:963d8beca55088b44c647e7d5ad2ea878ba8b4a7bb2a79956090305c2d3bb13a`。
- 新Portal Image ID `sha256:d3f452c48d5bc813cb18714d44d6118d35ca41ae6dbdfee292423b86e4891680`。
- 回滚代码镜像：`sg docker -c "docker tag ai-contest-portal:rollback-v05-20261129_025528 ai-contest-portal:dev && docker compose up -d --no-deps portal"`，随后核验Portal健康和网关认证路由。无需还原数据库；如遇意外数据问题，再从上述dump按正式恢复流程演练/恢复。

## 部署后验证

- PASS：Portal容器使用新Image ID，health `healthy`；`/healthz`在本机和`https://858144.xyz/healthz`均200。
- PASS：以管理员网页会话只读验证生产 `/materials/`、reader PDF页码、PDF下载、Notebook下载、`/visual-lab/`及8实验路由、本地CSS/JS资产均200；未更改账号/作业/课程数据（正常成功登录会按平台已有逻辑写一条`login_ok`审计记录）。匿名 `/materials/`和`/visual-lab/`均303跳登录；公网教材入口303，公网静态JS 200。
- PASS：V0.5隔离开发Portal先行检查；`python3 -m unittest discover -s tests/unit -v` 73项；10个Notebook于`--network none`、4GiB/2CPU限制下10/10执行0 error outputs；NumPy 2.2.6 parity通过。
- 运行容器观察：Postgres、JupyterHub healthy；Hub未重建；已有`nb-stu03`仍运行。本次部署只重建Portal。未重启Nginx（网关路由经新Portal实际请求已成功）。

## 仍未完成/未验证

互动实验仍8/40；没有渐进式训练、60点5级训练、代码执行判题worker、掌握看板/个性化布置、考试独立目录和自动收卷、Idle Culler豁免。教师材料CRUD、服务端/跨设备阅读进度未做；阅读进度目前只保存在本浏览器。无Playwright截图/真实浏览器视觉检查；全栈4人并发NOT RUN；V0.4 IDE旧集成套件此次未重跑。不能宣称V0.5整体完成。
