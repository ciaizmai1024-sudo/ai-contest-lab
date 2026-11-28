# V0.4 阶段性验收

基线 `30366245aeddb010d003b9aa720ffa071b0860df`。下列结果仅覆盖本轮实际实现，不表示整体需求已完成。

| 项目 | 状态 | 证据或缺口 |
|---|---|---|
| 首页不再导入题库 | PASS | 首页只执行数据库计数；显式刷新与启动导入保留 |
| 本地浅色主题、侧边导航 | PARTIAL | FastAPI/Jinja2及本地CSS实现；浏览器截图未验 |
| 课程详情与单个Notebook链接 | PASS | 集成测试验证已发布课程详情与404；没有改变学生文件 |
| PPT/PDF上传及权限 | PARTIAL | 已实现教师上传、公开/私有权限、大小/格式校验；单元/HTTP权限测试PASS。manifest版本集成、备份恢复及浏览器预览尚未完成 |
| 错误后自动泄露答案 | PASS | 练习页不自动展示；显式CSRF保护的自学按钮可查看；错题页不直接展示答案 |
| 答题结果防URL伪造 | PASS | 根据数据库最近答题记录展示；集成测试验证伪造参数无效 |
| 输出题空白敏感 | PASS | 集成测试区分连续空格；未实现数值容差及AST比较 |
| 分级提示/计时考试/复测 | PARTIAL | 新User ID行为记录、按序提示、到期同知识点不同题复测已做；旧记录不推断独立性。教师可调复习间隔未做；练习页内“限时模式”未做（180分钟计时只在模拟考试任务中实现） |
| 异步Hub阻塞 | PARTIAL | GPU探针、Docker采样、课程复制移至线程；未完成并发/超时压力验证 |
| 自定义Spawner | PARTIAL | 移除DockerSpawner全局Monkey Patch，子类finally释放预约；本轮`test_unified_env` 7项中4项PASS，`test_04/05/06`因宿主GPU被其他项目占满（可用16MiB）而FAIL，Hub按设计降级`cpu-fallback`；GPU空闲后需重测GPU模式 |
| 绝对磁盘余量保护 | PASS | 98%阈值保留，新增MIN_DISK_AVAILABLE_MB默认5120；单元测试覆盖 |
| 503根因与异常恢复 | PARTIAL | 消除部分Hub事件循环阻塞；无充分证据宣称历史503完全解决 |
| 账号UUID/网络隔离/Token撤销 | PARTIAL | 新练习视图按User ID隔离、同名重建测试PASS；UUID迁移、Hub路径和Token隔离未实施 |
| 教师任务、作业、考试 | PARTIAL | 教师布置已发布课程及人工确认已实现并通过HTTP测试；作业提交（`.ipynb`+截图不可覆盖快照、SHA256、教师人工评分、CSV导出）与180分钟**练习模拟**考试（服务端deadline、Portal重启不变、过期拒绝）已实现并通过HTTP集成测试；正式保密考试（隔离工作目录、自动收集最新Notebook、idle-culler豁免、审计）未实现。详见`reports/v04/homework_exam.md` |
| UI浏览器与截图 | BLOCKED | 本机缺Playwright与Chromium，未生成截图；未安装宿主依赖 |
| 提交快照存储 | PASS | Portal独占volume`ai-contest-lab_assignment_files`；快照目录/文件只读，学生仅能读自己的提交（第二学生404已验证）；Portal不执行Notebook代码；卷归档见`data/backups/assignment_files_*.tar` |
| 自动化测试 | PASS | 单元33项（新增`tests/unit/test_submissions` 4项、`test_timeutil` 3项）；集成`test_phase1`/`test_session_security`/`test_course_day`/`test_practice`/`test_course_materials`共43项PASS（须在仓库根目录运行，`test_session_security`需`PYTHONPATH=tests/integration`）。备份恢复演练见`review_progress_restore.md`、`homework_exam.md` |
