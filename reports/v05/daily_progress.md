# 教师每日学习进度看板（第一版）

状态：PARTIAL，仅Notebook保存/自动评卷事件基线已完成，开发HTTP验证PASS；全课程活动融合未完成，未部署生产。

## 已有页面

- `/teacher/daily-progress/?day=YYYY-MM-DD`：北京时间日期选择、有效学生数、当日有文件保存/评卷行为数、今日已评分/通过/待评任务、每学生保存Notebook数/评分数/通过/失败、最新/最高分、最近活动。
- `/teacher/daily-progress/{student_id}`：特定学生在日期范围的Notebook进度和评卷历史。
- `/teacher/daily-progress/{student_id}/notebooks/{notebook_id}`：教师看单份Notebook题目反馈和历史；评卷快照走独立只读下载route。
- `/teacher/daily-progress.csv?day=...`：CSV导出公式注入字符前缀处理。
- Notebook rubric内knowledge_id关联已在Mastery页以“Notebook实训”单独展示；普通练习分不计入独立掌握公式，避免将可能查阅参考资料的练习误称独立掌握。
- 所有教师route要求teacher/admin；students只能读取自己的`/student/notebooks/`结果，不能读取他人报告或snapshot。

## 统计定义与限制

Notebook当天保存活动来自host文件`mtime`落在北京时间当天的Notebook（按Notebook数量distinct计），不是自动保存实际时长/用户专注时间。评卷任务只统计rubric明确支持的Notebook。其他课程、在线练习、教材读页、实验点击和考试记录没有被伪造为Notebook学习时长；后续需要以各自事件来源融合。没有运行态Hub在线学生统计，未把Notebook进程长时间运行算作学习活动。

每日扫描约5分钟；保存后用于成绩对比的代码哈希仅统计code cell id/source，忽略outputs和execution_count。浏览器中未保存的编辑无法从Jupyter server端读到。

## 测试

- PASS：临时Postgres/SQLite事实数据验证保存时间和评卷任务显示；教师/学生role隔离、每日路由、个人详情和CSV可用。
- NOT RUN：生产部署、七日/30日趋势图、教材/题库/互动实验/考试多源融合、学生手机在线视觉检查、教师现场每日工作流评审。
