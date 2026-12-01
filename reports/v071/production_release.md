# V0.7.1 官方样题对齐发布记录

## 发布范围

用户明确审核通过并授权直接发布。Portal v0.7.1提供题目评级筛选（必考/高频/必要基础/变式强化/扩展/待审核）、学生/职工组分组、未掌握/错题筛选、官方编号展示与对应样题Notebook cell链接。

课程manifest以add-only方式增量发布15个独立V2 release：Day01核心/选学拆分、Day05 40题草稿、Day06/07 18题草稿、Day19官方预测接口及11个inline backend overlay。旧release ID/destination不变，新release destination独立；Seeder仍按add-only下发，不批量改写学生Home。

题目侧车：
- `curriculum/question_bank/official_alignment_v0.7.1.json`：给现有285个bank题提供评级、学生组、官方点候选和关联release。
- `curriculum/question_bank/official_points_v0.7.1.json`：学生组Module1 53个PDF编号与官方样题Notebook cell/source line一一对应。
- `curriculum/question_bank/notebook_alignment_v0.7.1.json`：为220本published Notebook的1,642个cell提供等级/point candidates；Portal课程详情页展示整份Notebook的分级统计及逐cell rating/official point IDs。
- 职工组题库目前为空，Portal明确提示，不纳入学生组必修率。
- 本次人工审核由用户明确批准；矩阵仍标注证据范围。学生组53点已有源cell映射；职工组逐题覆盖、错答/等价答案自动评卷、教师rubric仍未完成。

## 发布前验证

- Host unit：149项，144 PASS、5因host缺SQLAlchemy而SKIP。
- v0.7.1候选Portal + 临时PostgreSQL HTTP集成PASS：默认学生组必考/高频、评级筛选、未掌握/错题、职工组隔离提示、官方53编号/cell直达、课程详情Notebook/单元评级。
- `tools/publish_course.py --check`：PASS，38个published releases、220个Notebook entries，manifest checksum有效。
- Day19教师答案、Day09官方复刻/无泄漏流程、Day01核心讲解/独立题及Day05/图表空白题隔离Notebook smoke通过；Day01的genfromtxt/linspace/nan_to_num内容拆到13选学拓展。新空白题没有grader，不能据此宣称参考答案验证。
- Matplotlib/Seaborn/OpenCV本地JupyterLab浏览器图片显示PASS；backend V2为新destination，旧Notebook未覆盖。

## 生产部署

- Portal镜像：`ai-contest-portal:dev`，image ID `sha256:e6be1a3b4fc9f2c3a242397df454b5953104dad4043901e48c3aad6cde0b4d45`；首页标题v0.7.1，支持Notebook/cell评级展示。
- Portal healthy，本机healthz与公网首页HTTP PASS。加载Notebook/cell rating sidecar时仅重启Portal；Hub/Nginx/Postgres未重启，无数据库迁移。
- 发布前manifest备份：`data/backups/curriculum_manifest_pre_v071_20261201T235533Z.json`（0600）。Day01补发前另备份`data/backups/curriculum_manifest_pre_day01_core_20261201T001522Z.json`。
- 最新Portal回滚tag：`ai-contest-portal:rollback-v071-cell-ratings-20261201T011019Z`，回退到上一v0.7.1 Portal image `sha256:86707dc30fdc0c5131c8dd085a83764e80d0d7678149ff074f7567c8fe21ec62`。v0.7基线回滚tag仍保留。

所有新release的quality gate保留`UNVERIFIED`：用户审核已通过，但自动评分、参考解等价性、四学生并发和学生真实完成验收没有冒充PASS。

## 回滚

先将`curriculum/manifest.json`恢复到V0.7.1发布前备份（撤回课程目录，不删除目录/学生Home文件），再回滚Portal镜像：

```bash
cd /home/wubin/github/ai-contest-lab
cp data/backups/curriculum_manifest_pre_v071_20261201T235533Z.json curriculum/manifest.json
chmod 0644 curriculum/manifest.json
sg docker -c "docker tag ai-contest-portal:rollback-v071-20261130T234939Z ai-contest-portal:dev && docker compose up -d --no-deps --no-build portal"
```
