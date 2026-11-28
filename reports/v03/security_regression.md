# V0.3安全回归（阶段性）

## 复核

- 当前主分支基线仍为公开GitHub仓库；教师答案历史曾存在，当前`teacher_resources/`受.gitignore保护，Git历史未重写。
- 初始/测试密码泄露与轮换依赖管理员操作，未擅自改真实学生凭证或仓库可见性。
- Day10-Day20新增教师参考答案只在宿主`teacher_resources/`，不挂入学生Notebook容器；新Module2学生模型state_dict按任务要求作为教学资产在student release公开。
- 正式考试卷、hidden tests尚未创建/公开；本轮没有把其答案加入Git。
- 账号历史和答题记录仍以username为键，没有UUID迁移；尚不满足同名重建隔离目标。
- 学生Notebook仍具有Docker网络可达性风险；Hub持有Docker socket是控制面要求，未将Portal改为特权。

## 本轮新增控制

- Hub仅在受控spawn时写聚合资源JSON到独立named volume；Portal对该volume只读挂载，`/teacher/resources`仅teacher/admin可见，匿名/学生被重定向。
- Hub GPU探针容器无网络、read-only、cap_drop ALL、no-new-privileges、256MiB、pids 32；GPU设备请求只给探针进程，不给Portal。
- 资源快照不包含账号名或真实学生作品路径，只包含容器计数/聚合内存。
- 课程Seeder fd泄漏测试仍在原有单元覆盖范围；新增bugfix门将代码在临时工作目录执行，避免测试向发布课程目录写文件。

## 状态

| 项 | 状态 |
|---|---|
| 当前新增模块代码不含真实密钥/真实学生信息 | PASS（本轮扫描/文件树复核） |
| teacher_resources当前树继续忽略、不入学生镜像 | PASS（现有回归曾验证；本轮Day10-20新增答案处于同一隔离目录） |
| 公开仓库历史答案删除/转私有 | BLOCKED（管理员决定） |
| 泄露密码实际轮换 | BLOCKED（管理员执行；不擅自重置真实账号） |
| UUID身份及重名账号隔离迁移 | NOT RUN（需先数据库/用户目录备份和迁移设计） |
| Notebook与Postgres/控制面网络硬隔离 | NOT RUN（需隔离环境验证OAuth/WebSocket/保存） |
| 删除/禁用/撤销GPU时即时撤销Hub token和运行server | PARTIAL（session nonce失效已存在；Hub token、活跃容器即时撤销策略未完成） |
