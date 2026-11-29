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
| 电子教材基本中心/PDF阅读/下载 | PARTIAL | Portal已部署；生产管理员只读HTTP验证目录/reader/PDF下载，隔离开发栈验证学生登录/下载；缺教师CRUD/跨设备进度/真实浏览器。 |
| 配套Notebook导入/运行 | PARTIAL | 10份教材学生Notebook；现有Notebook镜像隔离执行10本0 error output；门户可登录下载，尚未自动装入Hub工作目录。 |
| 教师答案保密 | PASS | 教师PDF被ignore且未进入student catalog、Portal接口或提交Git；prod catalog/页面只暴露allow-listed学生文件。 |
| 互动实验40个 | PARTIAL | 8个本地NumPy实验、JS测试和NumPy 2.2.6 parity通过；dev与生产登录HTTP均验证8实验路由/本地资产200；真实浏览器交互/截图未测，其余32个未实现。 |
| 渐进训练60点×5级×变式 | NOT RUN | 本轮尚未建立任务/判题内容和证据表。 |
| 安全执行判题 | BLOCKED | 尚无隔离worker；不在Portal执行代码。 |
| 掌握度/个性化看板 | NOT RUN | 只有V0.4 PracticeAction/ReviewState证据，未定义最终算分/页面。 |
| 考试独立目录与自动收卷 | BLOCKED | 现有作业练习模拟不满足物理隔离和截止快照冻结。 |
| 桌面/手机真实浏览器截图 | NOT RUN | 本轮尚未执行。 |
| 4学生并发全链路 | NOT RUN | 未运行；11:03复测主机RAM available约57GiB、RTX3080只用1MiB，但生产Hub不用于压力测试，需独立全栈环境。 |
| V0.4 IDE Token不回归 | NOT RUN | 本阶段仅新增配置/服务，未动IDE路径；本轮未运行旧集成测试。 |
| Portal增量生产更新 | PASS（仅已测Portal子集） | 预先备份DB+旧镜像，仅重建Portal；生产健康与新路由通过。无DB迁移、Hub/nginx/学生容器不变。V0.5全体验收和Hub/考试/判题尚未部署/验证。 |
