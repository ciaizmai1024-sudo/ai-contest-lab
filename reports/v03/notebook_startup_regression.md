# Notebook启动稳定性回归（阶段性，2026-11-28）

## 已核实的启动503路径

- Nginx `/user/`反代到JupyterHub configurable-http-proxy，再到DockerSpawner Notebook `:8888`。
- 新容器启动后，Jupyter Server的8888端口并非立即监听；期间JupyterHub/CHP日志出现 `503 ... connect ECONNREFUSED <notebook-ip>:8888`。这说明访问发生于server readiness之前，不是磁盘文件丢失。
- 旧测试历史还有一个临时测试server的`/user/.../api`未在120秒内响应记录。对应容器在失败测试teardown时被移除，未保留容器日志；无法追溯当时进程的真实启动异常。不能据此宣称完全根因已排除。
- 一次35项失败中，CourseDelivery的`LoginDelivery`直接要求新SSO请求立刻得到200；实际`hub_login`会跟随到新起Notebook，ready前返回503。测试断言已改为接受中文ready页面503并校验登录下发；服务器ready路径由`CourseDelivery.setUpClass -> spawn()`单独等待并验证。

## 采取的稳定性措施

1. Hub Compose增加`/hub/health`健康检查，nginx依赖Hub/Portal healthy后启动。
2. `/user/`遇到502/503/504显示中文“Notebook正在启动”页面，每3秒重试；Hub启动资源拒绝会返回中文说明页。超时不自动停止/删除工作目录。
3. Hub在spawn前资源准入；可用内存<4096MB或根DATA_DIR卷达到95%临界水位时拒绝**新**server启动。已运行Notebook不被终止。
4. 有效GPU用户先读GPU并发槽位，再通过networkless/read-only短命GPU探针读NVML；无法采样或显存不足则CPU回退并写明原因环境变量。RTX 3080无MIG，不承诺显存硬隔离。
5. 修正JupyterHub hook：`Spawner`没有`post_start_hook`。现在包装`DockerSpawner.start()`的成功/失败路径释放预约；容器启动后GPU数由Docker实时容器统计接管。
6. 新增Hub健康和GPU/CPU资源状态快照，通过独立只读挂载给教师页；磁盘水位、CPU、MemAvailable、Docker Notebook数量/内存、GPU使用情况均可展示。

## 回归执行结果

- PASS：`tests.integration.test_course_day` 6项（改动ready期断言后单独运行）。
- PASS：课程、会话、locale、题库门户集合：一轮`Ran 40 tests ... OK`（含登录下发、Hub auth、答题流程）。
- PASS：`tests.integration.test_unified_env` 7项（统一镜像、CPU、CUDA、GPU模式切换文件保留）。这是磁盘准入强制阻断生效前的一轮真实完整GPU回归。
- PASS：Seeder描述符/资源准入单测21项；Hub fd泄漏测试包含重复下发。
- PASS：本轮受控模拟spawn在实际盘95.38%时被准入层拒绝，Nginx给中文“Notebook没有启动”页；隔离测试账号已删除。资源快照正确写入，`disk_critical=true`。
- PARTIAL/当前阻塞：最终Host快照根盘可用23G，按含保留块使用率95.38%，达到配置临界95%。因此最新再跑`test_unified_env`会在Spawner准入处失败，**这是当前预期的资源保护行为，不是GPU选择回退**。不得通过抬高阈值/删除未知数据绕开。
- 503启动ready路径经过测试辅助等待及Nginx retry页修正；仍需在管理员释放/扩展磁盘后连续新建Notebook、异常退出恢复、断网恢复的多轮回归，当前标NOT RUN/BLOCKED。

## 尚缺测试

- 多次Hub重启后server对账与保留WebSocket行为。
- 门户/PostgreSQL同时重启的恢复回归。
- 人为Docker网络故障后的自愈（生产网络未注入故障）。
- 并发登录测试（当前根盘临界，不执行压测）。
