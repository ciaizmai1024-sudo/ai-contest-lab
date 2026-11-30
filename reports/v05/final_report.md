# V0.5 阶段进展（Notebook评卷/每日看板，尚未最终验收）

## 生产状态

生产保留先前已上线的学生教材中心+8个NumPy实验；本次按用户单独要求，仅增量部署`/practice`格式容错评分补丁。Notebook扫描/评卷/每日进度、40实验和Mastery仍只在隔离开发栈，未部署生产。详细镜像/DB备份/回滚与生产smoke见`deployment_smoke.md`。

## 已开发（开发分支）

- 40个实验路由/本地计算及Playwright重点页面截图（见`visual_lab.md`和`screenshots/`）；
- 掌握度学生/教师页面；
- 在线专项练习格式容错判分已单独部署：输出题忽略空白/标点，按内容词元顺序判定；blank代码题优先AST并保留操作符/结构检查。
- Notebook rubric独立使用AST-only比较；`/practice`使用容错文本比较；
- Notebook文件稳定扫描、代码内容哈希去重、只读personal work目录、隐私rubric AST worker、Postgres `notebook_progress_v05`/`notebook_grade_tasks_v05`、不可变0440快照、学生立即检查、教师每日进度/CSV/教师快照下载。
- Day01支持4份Notebook（03填空9分、05错误修复5分、06独立实训10分、07限时测试6分），AST rubric v2，25个小题30分。未覆盖Day01讲解文件和其他128份课程Notebook。确切清单/百分比见`notebook_coverage.md`。
- AST grader只对照代码结构、不执行代码、不读saved outputs；不是任务书要求的执行型判题，不可把类型语义正确/Notebook实际运行成功当成已验证。

## 验证结果

- PASS：当前host unit 114项，其中109 PASS、5项SQLAlchemy worker测试因宿主没有SQLAlchemy而SKIP；另在Portal依赖镜像运行`tests.unit.test_notebook_grader` 5项PASS。
- PASS：40实验算法Node/真实库parity；25个Jinja模板解析、Python/JS语法。
- PASS：Playwright/Chromium隔离dev真实页面截图13张（材料/PDF/40实验/Mastery/Notebook学生评卷/教师每日进度），390px检查、Conv2d交互；无pageerror/console error。
- PASS：独立Postgres/Portal/Notebook-grader dev中真实Day01 03文件检测→请求评卷→9/9；JupyterHub Contents API通过同一student work path读取，HTTP PUT改错/改回使成绩8/9→9/9，说明扫描的是持久化目录内容；没有执行Notebook cells。
- PASS：新评分题带知识point IDs，Mastery独立分之外显示Notebook实训参考分；不把普通Notebook练习直接认定为独立掌握。隔离dev fixture/Playwright看到相应分项。
- PASS：teacher daily progress显示同一临时学生的mtime保存/评卷记录和成绩；student route读本人；教师可下载只读快照，student请求快照403。
- PASS：四人全Compose隔离并发的部分链路：登录、Hub启动、页面、在线题、contents隔离文件读写。没有grade-worker的四人高并发任务测试。

## 剩余目标

- 评分registry覆盖4/132=3.03%；Day02–Day19/综合样题尚无rubric。隐藏运行测试/执行判题runner、实际科学库结果测试、错误语义分类均未完成。
- 学生每日监控目前统计Notebook文件mtime/评卷，不推断专注时长；练习、教材、互动实验、考试活动尚未融合；教师专项布置/七日曲线未做。
- Progressive training 60点×5级×每点3套变式未实现。
- 考试隔离工作目录、自动保存监控、截止冻结/自动收卷/幂等重试/Idle Culler豁免及四人考试并发未实现。
- 真实PyCharm连接、Firefox/Safari与跨操作系统视觉测试NOT RUN。

因此仍为PARTIAL，不是V0.5最终验收。除专项练习判分补丁外，其余V0.5新代码未部署；未来部署worker/考试前需覆盖更大Notebook范围、完善执行型隔离评判、做完整4人判题/考试测试和DB/schema回滚演练。
