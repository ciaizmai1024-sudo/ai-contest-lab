# V0.4 续做：课件、提示和训练安排（阶段性）

## 数据备份与数据库变化
- 在新增表之前对实际Portal PostgreSQL执行了`pg_dump -Fc`，备份保存在受忽略的`data/backups/portal_before_v04_*.dump`，权限600；实测`pg_restore --list`可读取归档。
- **未做隔离库完整恢复演练**，不能宣称恢复已验证。
- 只新增表`practice_actions_v04`、`review_states_v04`、`learning_assignments_v04`，由现有SQLAlchemy `create_all`创建；没有修改/删除旧User、PracticeAttempt、课程或学生目录。尚未引入Alembic。
- 新表以现有User整数ID关联；**不是UUID迁移**，未完成Hub用户名/工作目录/token的身份隔离。历史username记录继续保留且不推断历史独立正确率。

## 课程课件（当前实现）
- 教师/管理员从课程详情页上传PDF/PPTX，分学生可见和教师专用；服务端校验登录角色、CSRF、课程发布状态、后缀、魔数、PPTX ZIP结构与展开大小，上限25MiB。随机ID存储，教师专用URL由服务端再次授权。
- 文件和元数据在Portal独占的`course_materials` Docker named volume，不在Git、学生Notebook容器或curriculum release内。PDF使用内联`application/pdf`与`sandbox` CSP，PPTX下载；上传后课程页立即可见，无需重启学生容器。
- 版本为单份文件`version=1`，附SHA256、大小及权限元数据；**尚未集成到共享课程manifest**、未实现修改/撤回/课件全量备份和人工审核，PDF浏览器内实际渲染未测试。
- PASS：`tests.unit.test_course_materials` 3项；`tests.integration.test_course_materials`使用隔离临时账号、PDF课件测试：教师私有文件学生404，公开文件学生200，学生上传403；测试仅清理自己创建的附件与测试账号。

## 教师任务和新记录
- 教师`/teacher/learning`为活跃学生布置已发布日课程；学生首页仅展示教师布置、教师确认的完成数。打开课件/Notebook不会自动完成；教师人工确认完成有审计记录。
- 新提交写`practice_actions_v04`（User ID、题号、正确与当前轮提示/答案是否使用）；提示1–3服务端按顺序开启；完整答案需显式CSRF POST，记录为answer事件。旧记录的提示情况未知，未伪造旧记录的独立正确率。
- 新的`/review/`使用`review_states_v04`安排当天、1、3、7天；提前答对不会提前推进。辅助答题不认定独立；旧错题页面仍保留原逻辑。**复测当前使用原题，不支持同知识点变式替换；没有教师可调间隔**。
- 实践集成测试：`tests.integration.test_practice`含提示顺序、错答反馈、防URL伪造及复习队列；`test_course_materials`额外覆盖教师布置与人工确认、学生无权确认。

## 本轮最终测试
- PASS：`python3 -m unittest tests.unit.test_course_materials tests.unit.test_resource_monitor tests.unit.test_gpu_slots tests.unit.test_seeding_security`，26项。
- PASS：`tests.integration.test_course_materials tests.integration.test_practice`，12项。
- NOT RUN：实际浏览器PDF/PPTX渲染、还原备份到隔离数据库、数据并发迁移、作业提交及180分钟模拟考试。
- BLOCKED/未实施：账号UUID及Hub路径迁移、Hub Token即时撤销、学生网络隔离。现有系统不可宣称严格考试安全。
