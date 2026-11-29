# V0.5 分阶段实施计划与执行状态

| 阶段 | 计划边界 | 状态 | 阻塞/验收 |
|---|---|---|---|
| 0 基线与保护 | git/compose/资源、DB备份、材料盘点、生产保护 | DONE | 基线见 `baseline.md`；部署备份目录可读，DB dump未实际恢复演练。 |
| 1 知识点注册 | 从现有题库topic生成确定性ID注册表、维持qid、覆盖报告、校验 | DONE (首版) | 97个topic、285/285映射；映射粒度仍需教师复核，不能直接当掌握度。 |
| 2 电子教材中心 | catalog/权限/真实页码/PDF阅读 | PARTIAL | 学生库/iframe/目录/页码跳转/下载/本地进度收藏与10个Notebook下载已部署；教师CRUD/服务端阅读进度/浏览器实测未做。 |
| 3 互动课堂 | 40个真实本地交互实验，Python参考算法比对 | PARTIAL (40路由) | 40实验、Node DOM shim控件重算、真实库关键算法对照PASS；Playwright重点页截图/Conv2d交互PASS。跨浏览器全操作验收未做；生产新32实验未部署。 |
| 4 渐进训练 | ≥60知识点×5级×可复现变式，显式独立/辅助证据 | TODO | 需要题目内容、测试配置、掌握策略和用户ID绑定记录；不伪造完成。 |
| 5 执行判题 | token/AST/隔离执行worker、限额、队列、持久状态 | PARTIAL/BLOCKED | 题库blank新增AST-only对照；独立Notebook扫描worker/PG队列/私有rubric/稳定快照支持Day01四本AST评分；未实现不可信代码执行runner/隐藏动态测试/资源sandbox。 |
| 6 掌握看板 | 以真实行为证据计算，教师与学生页面、针对性布置 | PARTIAL (dev) | ID-bound ReviewState/PracticeAction服务+学生/教师/详情页、7项单测、隔离HTTP/Playwright PASS；topic需教研审核，专项布置/长期曲线和生产部署未做。 |
| 7 考试隔离及自动收卷 | session目录、可验证文件快照、幂等worker、idle-culler协同 | TODO/BLOCKED | 当前单用户容器直接绑定个人work目录；需独立挂载/切换方案与写入冻结验证。普通子目录不能称物理隔离。 |
| 8 全站动线 | 在V0.4模板基础做下一步学习入口 | TODO | 应依赖已实现页面，不先造死链接/空壳菜单。 |
| 9 测试部署 | 单测、容器、浏览器、4人并发、回滚 | PARTIAL | Host unit与Notebook worker SQL tests、Playwright截图和4人登录/Notebook/练习并发片段PASS；Day01评分在隔离Worker HTTP 9/9通过。判题执行/考试收卷并发未跑；最新分支未部署生产。 |

## 已执行阶段1具体操作

- 新增 `tools/knowledge/build_registry.py`，从实际题库topic确定性构建注册表及报告。
- 新增只读 `portal/app/services/knowledge_registry.py`。
- 新增5个单元测试，验证原题ID全覆盖、topic ID稳定、答案不进入注册表、未审核关系为空、数据模型支持一题多知识点。
- 未改数据库、未改现有题库、未改Hub、未接触教师答案；没有部署生产服务。
