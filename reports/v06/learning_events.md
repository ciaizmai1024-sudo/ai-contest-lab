# V0.6 学习事件基线与迁移方案

状态：**NOT RUN（统一追加式事件模型未实现）**。不把当前保存时间倒推为过去学习行为。

## 现存模型/真实边界

- `PracticeAction`/`ReviewState`按用户ID保存在线答题与复习的有限证据；它们不是统一`LearningEvent`，不能覆盖Notebook、教材、实验和考试。
- `NotebookProgress`以用户/Notebook保留最新状态；`NotebookGradeTask`记录去重后的代码哈希评卷任务/快照。修改代码但未提交/未进入扫描队列的每次保存没有统一追加历史；后续扫描还可能只代表最近文件。
- 评卷任务创建/结束时间与文件mtime应分别解释。mtime只能表示文件系统时间，不能证明是谁主动学习或持续专注。
- 当前worker仅自动扫描评分registry的4个Notebook；其余manifest文件没有通用`NotebookSaved`活动事件。首次课程下发也不能计完成。
- 教材阅读位置在浏览器本地；互动实验仅有页面访问/本地计算，不等于完成；普通用户没有统一事件去重ID/模式版本。

## 目标事件字段（设计稿，尚未落表）

建议Append-only事件包括：`event_id`、`user_id`、`course_id/release_id`、`knowledge_id?`、`notebook_id?`、`event_type`、`occurred_at_utc`、`received_at_utc`、`source`、`dedupe_key`、`assessment_task_id?`、`code_hash?`、`source_revision?`、`schema_version`及最小安全元数据。不能要求未配置评分的Notebook填`score/correctness`。

候选事件：课程下发（非完成）、Notebook代码内容变更、主动提交、自动评卷开始/结束、独立练习提交、提示查看、教材翻页/达到明确定义的阅读事件、互动实验操作、考试收卷。输出/metadata-only Notebook保存应与真实代码变化区分。

## 后续工程要求

1. 先定义事件的产生主体、去重窗口、时区与重复打开语义；历史数据缺事件时保持缺失，不回填虚假时间。
2. 全manifest Notebook只记录安全、真实的文件/代码变化活动；评分未登记时结果状态必须是`unsupported/not_scored`。
3. 用不可变user_id、幂等key、独立`occurred_at`和`received_at`，确保离线/迟到事件归到实际发生日期；未来活动不能污染过去日期查询。
4. 增量DB migration只在独立DB完成迁移/恢复演练后申请生产授权；本轮无DB schema修改。
