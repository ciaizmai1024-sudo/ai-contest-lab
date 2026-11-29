# Notebook自动评分并发测试（隔离Full Compose）

状态：PARTIAL。四个临时学生同时从真实隔离JupyterHub登录、打开个人Notebook、Jupyter Contents API PUT保存填写答案、提交立即评卷请求。Notebook grader扫描四份独立个人目录，PG中创建四个各自绑定用户的任务，四人均收到Day01 code-fill `9/9`；测试的另一个页面序列已有单题错误/改回覆盖。学生不能通过API访问其他用户工作目录；对应代码SHA/快照路径包含user_id区分。

## 架构/吞吐限制

worker容器非root、无Docker socket、无外部端口，用户目录RO；目前worker是**单消费线程串行**AST判分，最多同时只能跑一个job，不执行Notebook代码。4个请求可能排队后串行处理，符合有界资源但未测高峰排队时间；不是“并行两个执行runner”的验收。

此次独立Full Compose网络/DB/用户目录/卷；Portal端口仅localhost `18085`。四学生从点击hub到Jupyter可用约4.68–7.98秒；Contents GET/PUT及grader返回均成功。Contents保存时创建代码内容hash job，幂等unique约束；outputs-only更改不会复评。

瞬时采样：4个Notebook各约124.6MiB、CPU 0.00–0.01%；worker约44MiB、1CPU/512MiB限制、Jupyter每个2GiB限制。测试期间Host另一个Strata进程重新占用GPU约11786MiB（nvidia-smi总11889MiB），MemAvailable约4.3GiB；Notebook均CPU-only，未停止Strata。数据是一次瞬时快照，不可归因worker吞吐或视作峰值容量SLA。

## 验证与清理

- 四个临时Notebook各保留自己的9/9评分；跨用户读/写403。
- 4名测试账号的个人服务器通过Hub API停止并等到4个`nb-v05g*`容器退出，probe/测试文件清除；随后隔离Full Compose `down`（未使用`-v`），卷保留。
- 生产Portal/Hub/用户目录未用于并发测试。

## 未覆盖

没有四人同时运行任意Python判题/运行隐藏测试，因为AST grader不执行；没有模拟考试开始/收卷/Idle Culler豁免；没有worker进程并行、慢任务积压/超时/内存限制测试；没有持续10分钟资源/错误率profile。因此4人完整Notebook自动判题/模拟考试验收仍NOT RUN。
