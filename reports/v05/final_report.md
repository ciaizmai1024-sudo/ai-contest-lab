# V0.5 阶段性报告（代码分支进展；新一批未部署生产）

## 已部署生产（上一阶段，Portal子集）

- 学生版教材中心 `/materials/` 与首批8个NumPy实验已部署到Portal；数据库无migration。
- 部署前DB dump/旧Portal image回滚点/生产smoke见`deployment_smoke.md`。

## 本轮完成但仍仅在开发分支

- 互动课堂扩至40个experiment routes：NumPy/Python8、Pandas10、可视化与ML6、OpenCV8、PyTorch8。输入和计算本地浏览器完成。40/40 route与UI配置匹配；Node shim逐个运行默认参数及修改首个控件后重算。关键运算在离线现有Notebook镜像对照NumPy/Pandas/sklearn/OpenCV/PyTorch。
- 掌握度服务和学生/教师页面首版：基于account-ID PracticeAction/ReviewState、qid去重、辅助行为分离、证据不足/到期复习状态；测试使用隔离DB fixture。教师可看模块聚合、逐学生详情和有数据证据的薄弱点，不代表教师已审核topic知识体系。
- 题库blank practice加入AST表达式比较（AST parse only，不执行）：布局/单双引号等价；字符串内容空格不折叠。执行型安全判题worker没有实现。
- 浏览器测试环境通过临时Playwright1.55/Chromium140在`/tmp`启动；真实页面截图9张在`screenshots/`，覆盖学生首页/教材/PDF/40实验/Conv2d/学生与教师掌握，以及390px手机。控件交互、console和溢出检查PASS。截图用隔离dev临时账号/合成fixture，无真实学生信息。
- 四名临时学生在独立Full Compose dev中并发Portal SSO、启动Notebook、看材料/实验/练习并提交np-02、访问Contents API；个人文件读写/跨账号403检查通过，随后停止并清理测试Notebook。启动时间5.44–9.60秒。该并发未包括判题/考试，非完整负载SLA。

## 本轮验证证据

- PASS：`python3 -m unittest discover -s tests/unit -v`，101项。
- PASS：25个Jinja模板解析；Portal Python编译、所有JS语法检查。
- PASS：真实库parity两工具：NumPy基础7类与高级Pandas/NumPy/sklearn/OpenCV/PyTorch关键路径。
- PASS：隔离dev 40条实验路由、material HTTP和mastery student/teacher/detail权限检查。
- PASS：Playwright截图/交互测试（9 PNG），四用户Notebook启动/练习部分并发。
- NOT RUN：浏览器Safari/Firefox/其他OS；所有40项逐项人工教学评估。

## 新一批尚未部署生产

当前生产仍运行前一镜像：只含材料中心与8个NumPy图解实验。**本轮40实验、mastery看板和AST填空判题没有生产更新**，按用户要求等剩余功能/测试稳定后再统一更新。

## V0.5未完成项

- ≥60个审核过的知识点×五级任务×每点至少3组变式；现有题库topic并非完整能力表。
- 独立grader worker/队列表/资源隔离/执行与隐藏测试、超时清理及错误反馈。
- exam独立工作目录、自动保存状态、截止冻结和幂等自动收卷、Idle Culler豁免、教师监控。
- 教师材料CRUD/封面/版本/阅读统计、mastery教师一键针对性布置及长时间学习曲线。
- 四人判题/考试/自动收卷全链路负载；生产/跨浏览器回归。

因此整体仍为PARTIAL，不能称V0.5达标。具体逐项见`acceptance_matrix.md`。
