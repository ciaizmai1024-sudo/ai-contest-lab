# V0.3 Baseline

- 观察时间：2026-11-28 18:45 左右（主机时区）。HEAD：`78b5d6fbccbf69c7870d51ab7b1cdd20e5d1a359`，工作树起始为干净状态。
- 执行限制：必须用 `sg docker -c` 访问 Docker；未执行 prune、镜像删除、迁移、真实账号停服等破坏性动作。

## 真实环境快照

| 指标 | 观测 | 证据 |
|---|---|---|
| 根盘 | 457G，总可用约24G，95% | `df -h` |
| 主机内存 | 62Gi 总量，约54Gi free，58Gi available；swap用1.3/8Gi | `free -h` |
| GPU | RTX 3080 12GiB；此刻 4MiB 使用、0%利用率、38C | `nvidia-smi` |
| Docker镜像 | Notebook stable 10.8GB；基础CUDA镜像10.1GB；CPU旧镜像1.33GB | `docker system df -v` |
| Docker build cache | 13.43GB（不可据此推断全部可安全删除） | `docker system df -v` |
| 服务 | nginx/portal/postgres/JupyterHub均运行，portal与postgres健康 | `docker compose ps` |
| 对外健康 | LAN `http://172.22.22.131/healthz` 200；公网 `https://858144.xyz/healthz` 200 | curl 实测 |
| 在线题库 | PostgreSQL问题表165条 | Portal容器SQLAlchemy count实测 |
| 活跃Notebook | 观察到学生Notebook与临时测试Notebook运行；未停止任何Notebook | `docker compose ps` + `docker ps` |
| 学生Notebook | 抽样现有Notebook的Python/torch导入正常，torch 2.14.1+cu130且CUDA可见；另一个样本Python可运行 | 容器内实际命令 |

主机指标历史和原始Compose状态保存在 `host_resources.json`。

## 503及可用性证据（历史日志，不等同于当前持续故障）

- JupyterHub容器在检查前约15分钟重启；历史测试日志仍保留上次Hub进程重启前的日志，不能据此断言当前状态。
- Hub/Nginx历史日志中的若干临时集成测试用户请求出现代理`ECONNREFUSED`与HTTP503；失败请求时Notebook端口8888尚未监听，之后测试容器运行。属于启动就绪竞态证据；用户标识已从报告中省略。是否存在Hub/代理状态对账问题仍待复现，不能声称唯一根因。
- 过去EMFILE/SQLite无法打开的历史问题已有Seeder fd泄漏修复；此刻Hub `/proc/1/fd`=38，limit soft 1024；过去24h当前查询未找到kernel OOM kill记录。该快照不证明长时间无泄漏。
- 现有JupyterHub `start_timeout=300`、`http_timeout=120`。测试辅助代码访问`/user/.../lab`轮询；失败路径允许看到启动期间503。需要追踪状态而不是单纯延长timeout。
- Hub容器无Docker healthcheck；JupyterHub健康与单个学生server readiness未通过外部统一状态页呈现。

## 教学资源现状

- Day01–Day09目录存在，manifest列出9个日课程；历史课程门报告记录PASS。当前抽样确认Notebook容器能执行Python/torch，但本轮尚未重跑所有Day质量门，因此本轮状态为“历史PASS / 本轮未重测”。
- 165题在数据库已加载，本轮确认165条；全量题目执行验证此前记录PASS，本轮尚未重跑题库验证器。
- 未发现Day10–20课程或OpenCV/PyTorch学生组模块二发布目录。

## 竞赛入口

本轮仅请求LAN及公网`/healthz`，二者均200；尚未用真实浏览器完成学生登录与Notebook WebSocket会话验收，记为未完整验收。不得据健康端点成功推断整条竞赛链路通过。
