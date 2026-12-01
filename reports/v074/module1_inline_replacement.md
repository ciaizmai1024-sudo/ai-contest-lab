# V0.7.4 学生组/职工组 Module 1 inline 版本切换

## 版本切换

按用户要求以V2 inline作为当前课程目录版本。学生组旧的`sample-student-m1-v1`、Day06–Day09 V1和非inline官方图表V2从manifest撤下；当前目录对应V2 inline release可见。新增`module1-official-visualization-v2-inline`，并将学生组53个官方点Notebook跳转更新到inline样题副本。职工组Module1 V1先前已撤下，现在继续使用独立`worker-module1-text-preprocess-v2-inline`。旧release目录、旧用户副本及答题历史全部保留；没有改写/删除个人文件，Seeder只add-only补发。

## 发布内容

- 学生组当前 inline 对应：`sample-student-m1-v1-v2-inline`、`day06-matplotlib-v2-inline`、`day07-seaborn-v2-inline`、`day08-sklearn-v2-inline`、`day09-module1-mock-v2-inline`、`module1-official-visualization-v2-inline`。
- 职工组当前 Module1：`worker-module1-text-preprocess-v2-inline`。
- V2课程quality gate仍`UNVERIFIED`；学生组官方图表练习保留空白单元，没有答案键/grader。

## 验证

- PASS：学生组官方图表inline overlay clean-kernel 40 cells、0 errors，产生1张PNG；候选Portal临时PostgreSQL HTTP确认旧课程链接404、V2链接200，53个官方点链接到inline样题。
- PASS：host unit 160项，155 PASS、5因宿主缺SQLAlchemy SKIP；`tools/publish_course.py --check` 36 published releases。
- PASS：7个启用学生账号仅按student组add-only seed 6个inline releases：27个release实际新增、15个up-to-date；未覆盖/删除任何原文件。当前用户目录保留旧V1副本。
- PASS：Portal v0.7.4健康、公网版本与healthz 200。仅重建Portal，不重启Hub、Postgres、Nginx或运行中的Notebook；无DB迁移。
- NOT RUN：真实学生浏览器端图片节点逐账号验收、四人并发。PNG MIME检查不等于浏览器验收。
