# V0.5 验收矩阵（当前）

状态只用 PASS / FAIL / NOT RUN / BLOCKED / PARTIAL，并以本仓库证据为准。

| 要求 | 状态 | 当前证据/缺口 |
|---|---|---|
| 开发前状态/仓库/资源核验 | PASS | `baseline.md`，HEAD/origin一致、服务清单、资源、文件素材清查。 |
| 开发前数据库备份 | PASS | `/tmp/ai-contest-v05-preflight.dump`，115KiB、0600、sha256记录；独立恢复 NOT RUN。 |
| 知识点稳定注册 | PARTIAL | 97个题库topic自动ID，版本1；不等于最终教学能力分类。 |
| 285原题全有映射 | PASS | 285/285题关联；题号与历史表未变。 |
| 一题可关联多知识点 | PASS | 服务结构及单测覆盖；当前生成的源topic映射本身多数单点。 |
| 题库覆盖报告 | PASS | `reports/v05/knowledge_coverage.md`。 |
| 教材资源文件真实存在 | BLOCKED | 指定两本教材PDF未发现；只有样题PDF，不当教材、不推造页码。 |
| 电子教材中心与教师管理 | NOT RUN | 未建catalog/阅读进度/页面。 |
| 互动实验40个 | PARTIAL | 已实现8个浏览器本地NumPy实验并与NumPy 2.2.6对照；其余32个未实现。页面路由尚未在隔离Portal HTTP栈验证。 |
| 渐进训练60点×5级×变式 | NOT RUN | 本轮尚未建立任务/判题内容和证据表。 |
| 安全执行判题 | BLOCKED | 尚无隔离worker；不在Portal执行代码。 |
| 掌握度/个性化看板 | NOT RUN | 只有V0.4 PracticeAction/ReviewState证据，未定义最终算分/页面。 |
| 考试独立目录与自动收卷 | BLOCKED | 现有作业练习模拟不满足物理隔离和截止快照冻结。 |
| 桌面/手机真实浏览器截图 | NOT RUN | 本轮尚未执行。 |
| 4学生并发全链路 | BLOCKED | 未运行；主机RAM可用约6GiB，RTX显存已释放后应重新评估，生产环境不可负载测试。 |
| V0.4 IDE Token不回归 | NOT RUN | 本阶段仅新增配置/服务，未动IDE路径；本轮未运行旧集成测试。 |
| 生产热更新 | NOT RUN（刻意） | 用户要求开发环境先测通再热更新；当前没有确认隔离开发Compose环境，本轮未碰生产运行容器。 |
