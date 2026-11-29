# 四人并发测试（隔离全栈，部分任务链）

状态：PARTIAL。测试运行在独立Compose `ai-contest-v05full`（Postgres/Portal/JupyterHub/nginx、独立network/secret/data/curriculum copy/volume，nginx只绑定`127.0.0.1:18082`，CPU notebook镜像；未接生产数据/网络/用户目录）。临时账号`v05stu0`–`v05stu3`只在该测试库创建。

## 同时运行流程

四个线程并发：Portal登录与Hub SSO → 启动各自JupyterLab → 打开Portal首页、教材、图解实验、练习题单 → 提交现有`np-02`题 (`arange`) → 读取个人Jupyter Contents API。4/4成功，解答反馈正确、所有页面/API 200。

- 启动时间样本：5.44s、5.58s、7.61s、9.60s（Hub启动就绪，不是平台性能SLA）。
- 每个工作目录通过Jupyter API有5个初始Notebook条目。
- 4份服务器在运行时各写不同的临时文件并读回；跨用户Contents API请求403。测试文件逐一通过Contents API删除；再用Hub API停止4个服务器并确认容器消失。
- 运行时单次资源采样：Notebook各约113.9MiB、CPU 0.00–0.02%；Portal约70MiB、Hub约147MiB、Postgres约29MiB。主机MemAvailable约57GiB，GPU显存使用1MiB。不是峰值profile/持续压测；测试没有执行大型模型训练。
- PASS范围仅为四学生登录、Notebook启动/读取、四页面请求、练习提交和目录读写/跨用户403。未观测数据串号/服务崩溃。

## 仍未验证

自动判题worker及模拟考试自动收卷尚未实现，故四人判题/考试链路NOT RUN；没有覆盖Hub/Portal重启、断网恢复、磁盘满、交卷临界竞态或长时间峰值。生产上未进行任何并发压力测试。不能据此声明任务书完整四人全链路验收通过。

## Notebook评卷worker新增的4用户并发片段（见grading_concurrency.md）
隔离Full Compose中4个临时学生同步登录/启动Notebook、打开材料/40实验/练习，并通过Jupyter Contents API PUT保存Day01 Notebook，再触发AST worker评分；4/4得到9/9，启动4.68–7.98秒。各自文件/数据库活动隔离、跨用户403，临时Notebook经Hub API停止。worker串行AST-only，不是执行型判题。测试时Strata占GPU 11786MiB/约4.3GiB MemAvailable，没有操作该外部项目。详见`reports/v05/grading_concurrency.md`。
