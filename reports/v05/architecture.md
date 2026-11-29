# V0.5 架构边界与决策

## 现状

Portal现有认证/CSRF/RBAC中间件、SQLAlchemy模型及模板由 `portal/app/main.py` 集中维护；部署栈为 Compose（nginx、portal、PostgreSQL、JupyterHub），学生单用户容器绑定本人持久目录。课程附件服务将文件保存在Portal专有卷中，按课程release和visibility隔离。该设计应作为V0.5的集成基础。

## 本轮的安全边界

1. 不在Portal中执行学生代码；不将Docker socket挂Portal；执行型判题若无已验证的容器边界，不开放执行判题端点。
2. 不下发 `teacher_resources/`、隐藏测试或私人试卷；教材注册只含实际存在且批准公开的素材。
3. 教材文件复用 `course_materials` 现有服务和访问检查，不能用“改文件URL”绕过教师专用可见性。
4. 旧Question ID、PracticeAction、ReviewState、作业、考试及提交记录不可重建/清空。知识点ID只新增映射层。
5. 保持JupyterHub原生Token验证与Portal会话边界原样；本轮不触碰`/_notebook_auth`和`ide_auth.py`。
6. 生产容器不能为开发验证而重建/重启。数据库schema变更优先先独立测试DB；写迁移和回滚步骤，未有独立栈时不做生产迁移。
7. 时间戳仍存UTC、页面明确显示北京时间；不依赖容器时区。

## 可迭代的数据流

- `curriculum/knowledge/registry.json`：稳定知识点定义（ID、模块、名称、难度、优先级、描述、题目关联）。题库以独立映射文件/生成报告与注册表连接，不复制题目内容。
- `curriculum/materials/catalog.json`：登记真实学生版PDF、页码目录及Notebook下载资源；教师答案不在catalog。Portal只提供catalog allow-list中的资源，文件path相对且限定materials/public或materials/notebooks，校验size/SHA并拒绝symlink/path escape。页码读取由PDF原生浏览器viewer；阅读位置/收藏目前为账号ID命名空间的本地localStorage。
- 互动实验前端本地计算，规范化配置和代码为静态同源资源；每个算法需和真实Python库参考测试对比。完成记录只有真正完成题目才可构成掌握证据。
- 渐进式训练的题目模板与答案/公开测试/隐藏测试分离。执行判题需独立受限worker和任务队列表；Portal仅提交job、读状态，不import/exec学生内容。
- mastery服务按账号ID绑定的独立答题、不同变式和ReviewState聚合，证据不足显式呈现；不得以点击、阅读、重复提交计为掌握。
- 考试收卷优先读取截止时已落盘的Notebook快照，采用数据库原子claim + 唯一提交约束 + SHA256清单；若无法冻结文件系统写入或建立独立exam volume，就只称逻辑隔离，不称物理隔离/安全考试。

## 当前实施选择

先实现无数据库破坏的知识点注册表和题库映射覆盖检查（配置文件 + 工具 + 单测），然后再以可复用服务增量扩展教材入口。后续模块（40交互实验、训练、隔离判题、看板、exam workspace）需要逐项建模、验证和提交；本文件不代表这些模块已完成。实际路由需使用现有依赖 `current_user`、CSRF校验和角色门控；达到复杂度时使用独立APIRouter，不做旧路由大重构。

## 部署选择

开发/测试容器须使用单独Compose project name、单独Postgres数据目录/卷及独立端口；不可仅改环境变量却指向生产数据库。若不能建立不冲突的旁路栈，测试只跑不触生产数据的单测/静态检查，API集成及真实浏览器标记BLOCKED。生产上线阶段需先备份、演练迁移、逐项验收、可回滚，不执行`down -v`。
