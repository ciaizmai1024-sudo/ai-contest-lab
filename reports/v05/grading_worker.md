# Notebook评分Worker隔离与现状

状态：PARTIAL（文件扫描/AST评分独立worker已开发和dev测试）；**任何Notebook代码都没有执行**。这是刻意的安全边界。Portal不直接执行用户代码、不挂Docker socket；worker容器无Docker socket、非root UID10001、用户组1000只读读学生work目录、仅worker挂载隐藏rubric目录、只读rootfs、cap_drop ALL、no-new-privileges、1CPU/512MiB/128pids、/tmp tmpfs noexec/nosuid，worker独占写快照卷。

Worker挂载学生用户目录为只读，openat逐级O_NOFOLLOW；限定注册Notebook、相对路径、大小25MiB/nbformat4/5000 cells。文件变化后做1秒稳定性二次读取。隐藏参考配置位于`.gitignore`的`teacher_resources/grading/`，由`docker-compose`只读挂载给worker；不在Portal镜像构建上下文（`.dockerignore`排除teacher_resources），不进入Hub/学生容器或公开提交。公开注册表不含参考答案。

队列使用Postgres `notebook_grade_tasks_v05`，内容/版本唯一约束去重；Portal在`create_all`中增加schema；`notebook_progress_v05`保存最新扫描/成绩。worker可恢复超过15分钟的running任务；immutable snapshot写到独立`grading_snapshots`volume，mode0440。worker每5分钟扫描所有受支持notebooks，学生手动请求force scan约5秒轮询。

## 现阶段grader

仅Day01 4份Notebook定义AST assignment/statement grader；expected表达式只在worker读取的private JSON。Worker解析nbformat4/AST，不信任saved outputs、不`eval`/`exec`。学生页面显示题号/状态/分值/通用反馈，不返回期望代码；cell定位不唯一转人工、不靠序号。开发HTTP验证：通过JupyterHub Contents API保存同一work文件，worker读取该host绑定目录，修改一道题后分从9/9变8/9，改回后9/9。


## 尚未完成的执行沙箱（不可声称符合完整要求）

任务书要求实际运行Notebook/函数并执行公开/隐藏测试，防止语义错误/伪输出。当前缺少真正的`grader-runner`独立测试执行边界、子进程kill/超时、内存/PID/输出/磁盘上限的执行型集成测试、DataFrame/Tensor类型/绘图/图片综合评分。目前yaml worker只做数据读取/AST，无需Docker socket。实现执行判题前需独立runner隔离父子进程与隐藏测试，Portal保持无socket；不允许简单把nbclient装进Portal或当前scanner worker后直接执行不可信Notebook。
