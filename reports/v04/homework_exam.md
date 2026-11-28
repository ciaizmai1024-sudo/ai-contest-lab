# 作业提交与180分钟练习模拟考试（阶段性实现）

## 作业提交
- 教师/管理员给单个有效学生布置已发布课程，可附课程说明；assignment固定记录`release_id`、版本和课程树校验和。资源checksum发生变化时，后续开始/提交拒绝，避免悄悄切换试题。
- 学生可以多次提交`.ipynb`与PNG/JPEG截图；Portal不执行Notebook代码。每次提交生成随机ID快照与文件SHA256，按用户ID/作业ID分版本，旧版本不可覆盖。限制：Notebook格式/文件扩展/魔数、单文件25MiB、单次50MiB、每用户500MiB；仅拒绝超配额新提交，不删除旧数据。
- 教师查看快照、下载Notebook/截图、人工评分0–100并保留评分记录；有权限的教师/管理员可导出CSV。学生只可读取自己的提交，教师范围按布置者校验。
- 入口：学生`/assignments/`；教师`/teacher/assignments/`。状态保存在新增表，不改变旧答题/课程/学生目录。

## 180分钟模拟考试
- 教师建立`practice_exam`模式作业时固定为180分钟；数据库在首次“开始”请求时记录服务器`started_at/deadline_at`，浏览器倒计时只是提示，提交端再次验证服务器截止时间。
- 运行体验使用公开Day09、学生组Module2和Module3训练资源；试卷引用课程树checksum，资源版本变化后拒绝继续。提前交卷、上传不可覆盖快照、截图、教师评分/CSV出口与作业共享实现。
- **只能标为练习模拟模式**：使用公开训练材料，不含隐藏测试；Notebook工作目录不是每场物理隔离，学生仍可读自己的日常work区；没有idle-culler考试豁免；截止后不会自动收集Jupyter工作目录中尚未上传的“最新保存文件”。学生必须在时限内上传最终Notebook和截图。
- 因上述边界，**不得宣称正式/保密考试系统已经完成**。正式考试仍需隔离工作目录、受保护考试材料、自动收集最新Notebook快照、审计、网络和会话控制验证后再启用。

## 测试与安全
- PASS：集成测试创建临时教师/学生/作业，上传Notebook+PNG，v1下载后提交v2并确认v1旧快照内容未被覆盖；临时第二个学生访问该作业URL与快照文件URL均为404，也不会出现在他人列表；教师人工评分87.5并导出CSV。
- PASS：创建包含三个模块资源的练习模拟，服务器deadline间隔为10800秒；重启Portal容器并等待健康检查后，会话deadline保持不变且学生登录会话仍可用（计时是服务端持久状态，不是浏览器倒计时）；将临时测试会话deadline置为过去后再次提交得到409。测试只清理自己创建的账号/作业/快照；因快照目录故意只读，清理需先`chmod`再删。
- 新增SQL表由`Base.metadata.create_all`增量创建；变更前备份位于`data/backups/portal_v04_homework_exam_*.dump`，已在`--network none`临时PostgreSQL真实恢复并计数。旧的`PracticeAttempt`和学生文件未迁移/删除。
- 作业固定记录课程树校验和，校验和不匹配时开始/提交返`409`（防静默换题）；该分支**尚无自动化测试**，仅代码逻辑，不得当作已验证。
- CSV对以 `= + - @ Tab CR` 开头的单元格前置 `'` 防公式注入；教师只导出自己布置的作业，管理员导出全部；同一提交允许多次评分（保留历史），CSV按评分行展开。
- 单测`test_submissions`（4项）覆盖不可覆盖版本、Notebook格式校验、用户配额、路径穿越拒绝、快照篡改（SHA256/大小/缺失）检测；结果汇总见`reports/v04/continuation.md`、`TEST_REPORT.md`。
- 卷备份：`data/backups/assignment_files_*.tar`、`data/backups/course_materials_*.tar`（权限600，`tar -tf`可列）；目前assignment_files快照卷为空（测试快照已清理），尚无真实学生提交。
- 本轮实际入口：学生`/assignments/`、教师`/teacher/assignments`、CSV `/teacher/assignment-grades.csv`；匿名访问`/assignments/`为`303`跳登录。
- 新增运维命令`python -m app.cli verify-assignments`（容器内）逐个提交快照重算SHA256/大小并与数据库清单比对；干净存储返`PASS`，人为在已存`.ipynb`末尾追加一字节后返`FAIL`并打印`MISMATCH`（集成测试实测）。删除只读快照需先给目录加写权限。
