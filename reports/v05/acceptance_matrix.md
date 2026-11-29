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
| 配套Notebook导入/运行 | PARTIAL | 教材10本在离线镜像执行0 error output；可下载上传Hub。Manifest课程Notebook共132本，自动评分目前仅Day01四本AST规则。 |
| Notebook自动评卷覆盖 | PARTIAL | Day01 03/05/06/07四份25题/30分；Hub Contents API保存→队列→AST分数9/9、改错8/9、改回9/9。覆盖4/132（3.03%），其余128份未配置。 |
| 教师每日学习看板 | PARTIAL | dev基于mtime/评卷任务按北京时间统计；学生列表/日详情/Notebook题目结果、CSV、教师快照下载HTTP通过。活动不含专注时长估计，未融合练习/教材/考试多源。 |
| 教师答案保密 | PASS | 教师PDF被ignore且未进入student catalog、Portal接口或提交Git；prod catalog/页面只暴露allow-listed学生文件。 |
| 互动实验40个 | PARTIAL | 隔离dev已实现/验证40路由；Node DOM shim 32项高级默认计算+控件变更重算，真实NumPy/Pandas/sklearn/OpenCV/PyTorch关键路径对照PASS。真实浏览器截图/全操作未测；生产仍为已上线前8项版本。 |
| 渐进训练60点×5级×变式 | NOT RUN | 本轮尚未建立任务/判题内容和证据表。 |
| 在线专项练习格式容错判分 | PARTIAL | 输出题忽略空白/标点并校验词元顺序；blank题用AST兼容布局且拒绝结构/操作符变更。单测与生产grade smoke PASS，已单独增量部署；不是V0.5完整发布。 |
| AST填空判题/Notebook worker | PARTIAL / BLOCKED | 普通Practice blank AST语义已移除；Notebook Day01有私有AST rubric/只读scanner/immutable snapshot/PG任务队列，AST-only评分dev 9/9。实际Notebook代码执行及隐藏运行测试BLOCKED/NOT RUN。 |
| 掌握度/个性化看板 | PARTIAL | dev学生/教师/详情页与7项评分单测完成，HTTP验证数据隔离和教师403/200；未部署生产、未审核全部topic、无专项布置/学习曲线。 |
| 考试独立目录与自动收卷 | BLOCKED | 现有作业练习模拟不满足物理隔离和截止快照冻结。 |
| 开发环境桌面/手机真实浏览器截图 | PARTIAL | Chromium Playwright已截图13张，覆盖Portal/教材/PDF/40实验/Mastery/Notebook评卷/教师日看板；390px页面检查通过。Firefox/Safari和生产截图未做。 |
| 4学生并发全链路 | PARTIAL | 隔离Full Compose四线程同步登录/启动Notebook/Jupyter Contents PUT/Day01 AST评卷4/4通过；独立目录/跨账号403。grader串行AST且无考试worker，判题执行/自动收卷并发仍未实现，不能算完整并发。 |
| V0.4 IDE Token不回归 | NOT RUN | 本阶段仅新增配置/服务，未动IDE路径；本轮未运行旧集成测试。 |
| Portal增量生产更新 | PASS（仅已测Portal子集） | 预先备份DB+旧镜像，仅重建Portal；生产健康与新路由通过。无DB迁移、Hub/nginx/学生容器不变。V0.5全体验收和Hub/考试/判题尚未部署/验证。 |
