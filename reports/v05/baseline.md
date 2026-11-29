# V0.5 基线检查

检查时间：2026-11-29 09:09（主机本地时间；数据库仍按UTC）。最新代码已同步：`HEAD = origin/master = de6b9af0ac38eae1137617154281fde79e6ef986`，分支 `master`，起始工作树干净。`git fetch origin` 已执行。

## 主机与服务

| 项目 | 结果 |
|---|---|
| Compose | `docker compose ps` 首次因当前 shell docker socket 权限报 permission denied；改用项目约定 `sg docker -c` 后读取成功。nginx、portal、postgres、jupyterhub 均运行，Hub/Postgres healthy；Portal 状态正常（后续由冒烟确认）。未停止容器。 |
| 根盘 | `/dev/nvme0n1p2` 457G，总用166G、可用268G、39%。未删除镜像/缓存/卷。 |
| 内存 | 62GiB总、56GiB used、约6.0GiB available、swap已用1.8GiB。不是适合做重负载测试的状态。 |
| GPU | 基线时RTX 3080 12GiB，11897MiB已用；Strata进程占11794MiB。用户随后告知资源已释放；09:11重新读取 `nvidia-smi`，现仅1MiB占用、无运行进程。后续GPU验证可进行。 |
| 公网 | 本轮未探测公网访问，避免把生产可用性误报成验证结果。 |

## 代码和数据基线

- Portal 为 FastAPI/Jinja2/SQLAlchemy，所有旧路由集中在 `portal/app/main.py`；现有 service：`course_materials.py`、`submissions.py`、`timeutil.py`、`ide_auth.py`。
- 数据模型：User、Question、PracticeAction、ReviewState、LearningAssignment、HomeworkAssignment、ExamSession、AssignmentSubmission、AssignmentGrade 等；启动期 `create_all` 和少量SQL手工迁移，没有 Alembic。
- 课程发布机制：`curriculum/manifest.json` 中22个release；release目录在 `curriculum/releases/`。题库285道、97个原始topic标签；题目ID必须保留。
- 现有课程材料服务按release存放，只允许PDF/PPTX上传，Portal私有卷，支持学生/教师可见、格式检查、SHA256；不是全站图书馆，也没有教材目录/页码/阅读进度。
- 初始只读清查时`references/`只有两份样题；用户随后补充`references/`内真实素材（两个学生版教材PDF、两个教师答案PDF、配套Notebook zip）。学生教材实测60页和123页，已用PDF TOC建立物理页码索引；教师答案保持本地、ignore、不加入dev catalog。Notebook zip包含10份学生Notebook。
- JupyterHub原生Token、VS Code/PyCharm网关功能由上一提交实现；V0.5不得替代认证路径。

## 备份与保护

- 开发前已对运行中PostgreSQL执行 `pg_dump -Fc`：`/tmp/ai-contest-v05-preflight.dump`，115KiB，权限0600，SHA256 `b1be23b36dfcde33a610aecc91d6cdb324fd076e3122a0660c66b51ad1480095`。这是同机临时备份，尚未做恢复演练，不能视为完整灾备。
- 当前数据库/教材/作业卷没有修改；项目要求不影响生产，所以本轮迭代采用独立测试配置/不热更新生产。测试需避免复用生产DB或真实学生身份。
- 未打包 `teacher_resources/`、`.env`、数据库文件或个人数据到Git。

## 结论及限制

用户给出的V0.5任务包括40个可交互实验、60个多级题目组、容器级判题、掌握度分析、独立考试目录+幂等收卷、截图及4人并发，显著大于一个安全变更批次。必须按可验证子阶段交付，不能将空壳页面称为功能完成。真实教材缺失；GPU目前已释放；宿主可用RAM仅约6GiB；没有生产旁路的第二套Compose环境尚未确认。其后已搭建`ai-contest-v05dev`独立Postgres+Portal最小开发栈（专用/tmp课程副本、数据库目录/网络/卷/端口/secret/镜像），只用于材料库HTTP检查；没有开发Hub/nginx，也没有运行整栈课程/IDE/判题/考试测试。开发栈资源仍由本轮后续记录。未经独立环境全套验证和明确部署步骤前不重建/重启生产服务。
