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
| 分级提示/计时考试/复测 | PARTIAL | 新User ID行为记录、按序提示、到期同知识点不同题复测已做；旧记录不推断独立性。教师调间隔、限时/考试尚未完成 |
| 异步Hub阻塞 | PARTIAL | GPU探针、Docker采样、课程复制移至线程；未完成并发/超时压力验证 |
| 自定义Spawner | PASS | 移除DockerSpawner全局Monkey Patch，子类finally释放预约；GPU模式切换集成测试PASS |
| 绝对磁盘余量保护 | PASS | 98%阈值保留，新增MIN_DISK_AVAILABLE_MB默认5120；单元测试覆盖 |
| 503根因与异常恢复 | PARTIAL | 消除部分Hub事件循环阻塞；无充分证据宣称历史503完全解决 |
| 账号UUID/网络隔离/Token撤销 | PARTIAL | 新练习视图按User ID隔离、同名重建测试PASS；UUID迁移、Hub路径和Token隔离未实施 |
| 教师任务、作业、考试 | PARTIAL | 教师布置已发布课程及人工确认已实现并通过HTTP测试；作业与考试尚未实现 |
| UI浏览器与截图 | BLOCKED | 本机缺Playwright与Chromium，未生成截图；未安装宿主依赖 |
| 自动化测试 | PASS | 课件/资源/GPU/下发单元26项；练习/课件集成13项；备份恢复演练见review_progress_restore.md |
