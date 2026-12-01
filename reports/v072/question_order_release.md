# V0.7.2 专项练习顺序与默认筛选发布记录

## 变更

- 专项题单按课程训练顺序排序：Module1 Day01–Day09 → Module3 Day10–Day13 → Module2 Day14–Day19；同一天保持题库bank.json中的原始题目顺序。`/practice/next`同样采用该顺序。
- 默认筛选学生组「必要基础」，符合先学基础再做必考的顺序；可切换必考/高频/必要基础/变式强化/扩展/待审核、学生组/职工组、未掌握和错题。
- 稳定题目ID、PracticeAction、ReviewState及历史答题不变；只加排序键元数据，不迁移数据库。

## 验证

- 单测验证 sidecar training_order 的模块先后：np-01 < cv-01 < pt-01。
- 隔离 Portal + 临时 PostgreSQL HTTP integration PASS：默认筛选为必要基础，第一题np-01；page分页和`/practice/next`均按课程顺序；分级、组别、未掌握、错题和官方53点cell链接通过。
- Host unit：149项，144 PASS、5因host缺SQLAlchemy而SKIP。
- Manifest：38个published releases、220 Notebook entries，`tools/publish_course.py --check` PASS。

## 发布

Portal v0.7.2镜像与侧车`official_alignment_v0.7.2.json`/`notebook_alignment_v0.7.2.json`已部署；默认列表先显示学生组必要基础题，后续按Module1→Module3→Module2课程顺序、同一天按bank.json原始次序展示，`/practice/next`也共用该排序。无DB schema变更、无学生Home写入/删除；JupyterHub按课程清单add-only下发。

生产验收：候选Portal临时PostgreSQL HTTP集成PASS；生产Portal healthy，公网首页v0.7.2、`/healthz` HTTP 200，`publish_course --check` 38 releases/220 Notebook PASS。Portal image `sha256:1135a4e9e564267e4e05787dcf736294853e4e01390cf1b5c6e3d50341a7a8bb`；rollback tag `ai-contest-portal:rollback-v072-20261201T013305Z`，旧镜像`sha256:e6be1a3b4fc9f2c3a242397df454b5953104dad4043901e48c3aad6cde0b4d45`。生产标题显示v0.7.2，质量及未完成项见`reports/v071/production_release.md`。
