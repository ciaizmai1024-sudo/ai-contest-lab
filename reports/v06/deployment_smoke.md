# V0.6 Day00有限试运行生产部署记录

**最终活动预览：V3，质量状态UNVERIFIED。** 用户明确要求部署Day00后，只发布了A/B/C无自动评分课程；不是完整V0.6上线，所有能力ID教研审核仍pending。

## Release历史与当前状态

- V2（`day00-python-foundations-v2` / `模块零Python基础/Day00_V2`）曾短暂发布。它的C单元用`Path.write_text`重建同名示例CSV，存在重跑覆盖学生对该样例文件修改的风险；发现后将V2撤回`published=false`。V2 release文件保留，可能已经seed的个人副本不删除/不覆盖。不能断言没有外部学生在短暂窗口登录。
- 当前V3（`day00-python-foundations-v3` / `模块零Python基础/Day00_V3`）：3个Notebook、学习路线、总结和样例CSV，共6个release文件。课程读取随release下发的示例CSV；独立输出使用`Path.open('x')`，已存在时捕获`FileExistsError`并保留内容。
- 当前root manifest有24条记录（23 published，V2保留为unpublished）及135个published Notebook entries。Day00 V3只有3个可读标签；stage注册的32个细粒度ID仍pending，未进入正式master registry。没有评分注册、成绩或Mastery证据。
- `quality_gates`为`UNVERIFIED`，不是PASS。Notebook答案运行只验证演示流程，不包含隐藏测试、自动评分或教师逐点审定。

## 备份与发布前置

- Day00前manifest备份：`data/backups/curriculum_manifest_pre_day00_v06_20261130T083641Z.json`，0600，SHA256 `5907d13fa209ceda6ff2f4a4944fbab54e6db9732c71c5382f5af30396d8823f`。
- V3发布前（V2仍为published）的manifest：`data/backups/curriculum_manifest_pre_day00_v3_20261130T090603Z.json`，0600，SHA256 `c5bc18e9194f75b68e5b4e37aee7b5daedbd4b33f4f48ac2efec3f608d5eb1ad`。
- 两次均无数据库修改/schema迁移，无需数据库恢复；回滚重点是manifest状态，不删除用户数据。
- root `curriculum/manifest.json`发布后设0644。此次发现publisher复用受限`.tmp`时可能将公开manifest保留成0600，导致Portal非root无法读取；`shared/course_manifest.save()`已修为强制0644并加入回归测试。

## 生产验收

- PASS：V3 `tools/publish_course.py --check` 23 published releases；V2为published=false、V3 true，二者保留release checksum匹配。
- PASS：生产管理员只读`GET /courses/`和`GET /courses/day00-python-foundations-v3`看到Day00试运行预览，既有课程仍显示。
- PASS：临时隔离目录运行实际Hub Seeder：V3六个文件只复制一次，重复执行不会覆盖临时学生修改。**该测试没有写任何真实学生Home**。下次Hub登录时add-only发放；不做批量回填。
- PASS：Portal原镜像不变`sha256:b8a5b5b34c05413ea14bf825b7028a161c87ea557fdb7f298484b3d05e94a205`；Portal healthy、本机/公网`/healthz` 200。没有重建/重启Portal、Hub、nginx、Postgres；未要求停止学生Notebook。
- V3的3本Notebook先前在无网络、1CPU/1GiB Notebook镜像各执行一次，0 error output；C阶段在相同临时工作目录用干净内核连续执行两次，独占输出CSV SHA不变。Production真实学生启动/保存测试、Playwright、四人并发、PyCharm、grader均NOT RUN。

## 回滚

只停止新学生收到V3、保留文件和现有用户副本：

```bash
cd /home/wubin/github/ai-contest-lab
python3 tools/publish_course.py day00-python-foundations-v3 --retract
python3 tools/publish_course.py --check
```

精确回到V3发布前可恢复`curriculum_manifest_pre_day00_v3_20261130T090603Z.json`，此时V2会重新成为published；彻底撤回Day00需恢复`curriculum_manifest_pre_day00_v06_20261130T083641Z.json`。恢复目标必须mode0644。撤回/恢复manifest不会删除任何release文件或学生目录中的已seed副本；禁止递归删除用户数据。

V0.6工作台、LearningEvent、执行型评分、安全grader、Mastery/教师看板、Day01–Day20升级均未发布。