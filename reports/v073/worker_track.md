# 职工组选手账号与任务书训练路径（V0.7.3生产发布）

## 任务书依据与范围

依据`references/职工组样题.pdf`及`docs/sample_analysis_worker.md`：模块一通信文本预处理35处填空、模块二垃圾短信分类19处填空、模块三银行卡检测8处填空。官方没有提供`task1.tar`/`task2.tar`/`task3.tar`；模块一PDF遗漏的停用词表、模块二数据文件及若干参数不自行冒称官方值。模块三与学生组要求相同，独立放入职工组目录。

## 实现

- 新账号角色`worker`（页面显示“职工组选手”）；教师可创建/管理学生组和职工组选手，管理员可管理所有角色。职工账号沿用Portal登录、Hub SSO、独立用户目录及首次改密机制，不修改users表结构。
- worker主页及课程目录按manifest `groups: ["worker"]`过滤；学生账号看不到职工组release，职工账号看不到仅学生组release；直接访问对方课程/题目返回404。Hub Seeder按Portal auth_state role筛选发布课，避免职工账号收到学生组课程；现有 add-only 语义保留。
- 职工组课程已发布：模块一Matplotlib故障后新增独立inline V2（v1撤出目录但保留release/个人文件）、模块二短信分类、模块三银行卡检测。模块一/二是基于PDF要求的教学笔记与合成数据；模块三是学生组相同考点样题的职工组独立副本，并含八考点完整讲解。quality gate均为`UNVERIFIED`。
- Portal v0.7.3及Hub role-aware Seeder已部署；manifest当前41个published release。Portal/Hub healthy，学生组旧release和个人目录保留。职工组账号需教师/管理员在账号管理页创建。

## 验证

- PASS：模块一、模块二、模块三完整讲解Notebook在隔离Notebook镜像、无网络执行，分别10/9/12 cells，均0 error outputs。模块三PNG MIME 6张；临时答案填充的8空练习clean-kernel输出合成卡号1234 5678 9012 3456。只验证示例与算法链路，不代表自动评分验收。
- PASS：账户/课程过滤单测；Seeder group-scope安全测试。host unit 158项，153 PASS、5因宿主缺SQLAlchemy而SKIP。
- PASS：候选Portal + 临时PostgreSQL HTTP冒烟：教师创建worker账号、worker主页/课程展示、学生/职工课程与题目交叉访问404。
- PASS：manifest检查41个published releases；production HTTP健康/首页v0.7.3通过；student/worker课程跨组HTTP访问404；运行中的nb-stu01/02/03未重启。
- PASS：当前1个启用worker账号通过role-scoped Seeder收到3个当前worker课程（add-only）；不重启Portal/Hub/用户Notebook。
- NOT RUN：实际JupyterLab浏览器图片节点、四人并发、职工组逐空教师审核、grader。留空样题本本身不作为clean-kernel通过项。

## 后续

生产教师/管理员可在`/teacher/`新增“职工组选手”账号并设置初始密码。职工组在线题库/自动评分仍未实现；教师应逐空审核题意与评分标准。真实Hub用户登录、工作目录、首次改密及add-only下发需首次职工账号创建后实测。生产回滚和镜像/manifest备份见`production_release.md`。
