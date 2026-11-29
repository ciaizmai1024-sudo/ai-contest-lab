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
| 两本学生版教材文件/真实页码 | PASS | 用户提供的学生PDF实际为60页、123页；PDF目录范围按内容核对，真实文件SHA固定。 |
| 电子教材基本中心/PDF阅读/下载 | PARTIAL | 已实现登录后目录、原生PDF iframe、页码跳转、下载、本浏览器本账号阅读页和收藏；隔离Portal HTTP PASS；缺教师CRUD/跨设备进度/真实浏览器。 |
| 配套Notebook导入/运行 | PARTIAL | 10份教材学生Notebook；现有Notebook镜像隔离执行10本0 error output；门户可登录下载，尚未自动装入Hub工作目录。 |
| 教师答案保密 | PASS（开发材料边界） | 教师PDF被ignore且未进入student catalog、隔离dev curriculum或HTTP接口。 |
| 互动实验40个 | PARTIAL | 已实现8个浏览器本地NumPy实验并与NumPy 2.2.6对照；其余32个未实现。交互页面HTTP/浏览器NOT RUN。 |
| 渐进训练60点×5级×变式 | NOT RUN | 本轮尚未建立任务/判题内容和证据表。 |
| 安全执行判题 | BLOCKED | 尚无隔离worker；不在Portal执行代码。 |
| 掌握度/个性化看板 | NOT RUN | 只有V0.4 PracticeAction/ReviewState证据，未定义最终算分/页面。 |
| 考试独立目录与自动收卷 | BLOCKED | 现有作业练习模拟不满足物理隔离和截止快照冻结。 |
| 桌面/手机真实浏览器截图 | NOT RUN | 本轮尚未执行。 |
| 4学生并发全链路 | BLOCKED | 未运行；主机RAM可用约6GiB，RTX显存已释放后应重新评估，生产环境不可负载测试。 |
| V0.4 IDE Token不回归 | NOT RUN | 本阶段仅新增配置/服务，未动IDE路径；本轮未运行旧集成测试。 |
| 生产热更新 | NOT RUN（刻意） | 隔离dev仅启动独立Postgres+Portal验证教材HTTP；未启动dev Hub/nginx，未接四人Notebook考试链路。生产运行容器/DB/用户目录未碰。 |
