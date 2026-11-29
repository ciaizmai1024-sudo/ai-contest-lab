# Notebook自动评卷（Day01 AST首阶段）

状态：PARTIAL。此阶段已实现“注册表→安全只读扫描→稳定文件快照→DB队列→AST单题评分→学生/教师状态页面”。它不执行学生代码，不构成任务书要求的执行型三级判题。新DB表/worker/页面仅在隔离dev stack验证，生产没有新增worker或迁移。

## 路由

- 学生：`/student/notebooks/`、`/student/notebooks/{notebook_id}`、POST `/student/notebooks/{id}/request-grade`。
- 教师：`/teacher/daily-progress/?day=YYYY-MM-DD`、`/teacher/daily-progress/{student_id}`、`/teacher/daily-progress/{id}/notebooks/{notebook_id}`、CSV `/teacher/daily-progress.csv`、snapshot下载 `/teacher/notebook-grades/{task_id}/snapshot`。
- Portal没有学生文件夹挂载、不扫描任意个人文件、不执行代码；扫描/AST属于独立`notebook_grader`服务。

## Registry与覆盖范围

清单及准确覆盖见`notebook_coverage.md`：manifest 132份Notebook，当前仅Day01的03/05/06/07四份评分（25题/30分），讲解Notebook不评分，覆盖3.03%。规则版本2；私有rubric预期源码不入Git，不在Jupyter学生容器。

题目定位先用cell.id/marker/目标变量，绝不只用单元格序号；cell缺失/歧义转`manual_review`。实现AST only: 按assignment target取AST RHS或比较单条statement，接受Python结构等价但不执行；Saved outputs不参与评分。字符串题字符串字面值通过AST比较保护内部空格。

## 变化检测与快照

worker只枚举manifest/registry明确列出的学生Notebook：host个人目录只读挂载、逐段openat/O_NOFOLLOW、防符号链接和穿越；限定用户名、.ipynb、25MiB和nbformat4/5000 cells。第一次读到新代码后等1秒二次读；大小/mtime/hash有变化则本轮跳过等待下次。保存full SHA、代码内容SHA（code source+cell id，不含execution_count/output）、size、last mtime/saved time。相同`user_id+notebook_id+release_version+rubric_version+code_sha256`有唯一任务，输出/metadata变化不重复评卷；代码变化产生不可变快照和新job。快照0440、不覆盖。

worker每5分钟全量扫描，学生“立即检查”置account-bound force_scan，worker约5秒轮询该标记；Worker重启后15分钟以上`running`任务回queued。单worker队列只有一个评卷进程；执行型worker并行数限制、kill难题任务尚未实现。

## 真实测试

- PASS（独立SQLAlchemy SQLite单元测试，运行于Portal镜像以取得项目SQLAlchemy依赖）：cell id/marker定位、插/删单元格不改变定位、歧义人工审核、代码hash忽略outputs、symlink拒绝、内容变化建新job、相同代码/outputs保存不重复排队、worker处理队列、不可变0440 snapshot、stale running job重启恢复。
- PASS（隔离dev Full Compose+临时Portal DB）：在`v05day01`专用工作目录放全对Day01代码填空Notebook，点击学生立即评卷，worker扫描返回9/9且页面不包含expected expressions；编辑代码产生新code hash/新任务。
- PASS（同隔离dev，Jupyter真实文件保存链路）：Hub启动Notebook容器，先通过Jupyter Contents API读取个人home内已seed路径，再用Contents API PUT把某一答案改错并保存；点击立即评卷后同一文件重新读取且成绩变成8/9；再通过Contents API改回后恢复9/9。worker读取的是DockerSpawner个人home同一个bind mount；没有信任保存outputs。
- PASS：隔离Full Compose四个临时学生并发通过Contents API保存Day01 03 Notebook并立即请求评卷，4/4得到9/9，各自用户ID/个人工作目录分离；worker单线程串行处理任务。
- NOT RUN：PyCharm/VS Code真实客户端写入、浏览器未保存buffer、Notebook代码运行/隐藏测试、kernel wall-clock超时/内存/pid限制及绘图/模型output评定。执行型grader尚未实现。
