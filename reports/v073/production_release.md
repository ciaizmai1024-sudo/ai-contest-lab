# V0.7.3 职工组账号与课程生产发布

## 发布内容

- Portal role新增`worker`（职工组选手）；教师可创建/管理学生组与职工组选手，管理员可管理全部角色。worker主页只显示职工组课程，Portal课程/题目按组校验；student账号不能浏览职工组release。
- Hub Gateway从认证state传递role；Hub Seeder和pre-spawn按`worker`筛选`groups`，只向该组账号add-only下发对应课程。学生旧release/个人目录保持不变。
- 发布职工组模块一 inline V2、模块二短信分类、模块三银行卡检测；模块一V1已从当前目录撤下，但release和个人文件保留。模块三包含八考点完整讲解Notebook + 保留空位的任务书练习Notebook及合成图像数据。
- 根据用户明确授权发布。三项quality gate均保持`UNVERIFIED`，不代表逐空人工评分验收/安全判题通过。

## 测试

- host unit 158项：153 PASS、5因宿主缺SQLAlchemy SKIP。
- 临时Portal+PostgreSQL HTTP集成：教师创建worker账号；worker看到三门职工课程，学生看不到；跨组直接访问课程/题目404。
- Seeder unit确认worker只收到worker组release。
- 模块一/二/三完整讲解Notebook分别10/9/12 cells，隔离无网络Notebook镜像执行0 error outputs。
- 模块三讲解生成6个有效PNG image MIME；将8处填空按任务书要求在临时副本填齐后clean-kernel运行0 errors，输出虚构卡号`1234 5678 9012 3456`。没有向已发布练习本写答案。
- `tools/publish_course.py --check`：41 published releases，校验和PASS。
- NOT RUN：生产JupyterLab浏览器图片节点、四人并发、自动评分/grader。已有1个启用worker账号；修复后Seeder add-only为其投递当前3个worker课程，未重启Portal/Hub/Notebook。真实浏览器图像确认仍NOT RUN。

## 生产部署

- Portal v0.7.3 image `sha256:c7e4b0207ae2269c67e6fa3a6c39383c65351afd9feec2d23083bab607567d5f`；Hub image `sha256:32c66793785a9d7263d90e66db35051044b36a3dd3cdd00617335623aadb2cee`。rollback tags：`ai-contest-portal:rollback-v073-20261201T074352Z`与`ai-contest-hub:rollback-v073-20261201T074352Z`。
- 仅重建Portal/JupyterHub；部署前manifest备份`data/backups/manifest_before_v073_worker_20261201T074352Z.json`。Postgres/Nginx未重启，无DB schema变更。
- Portal与Hub healthcheck healthy，公网首页v0.7.3、`/healthz` 200。部署前后运行中的`nb-stu01/02/03`容器ID一致，未重启/停止。
- manifest当前41个published release。模块一V2发布后，对当前启用的worker账号执行一次role-scoped Seeder add-only补发；结果为3个当前worker release均`delivered`。没有打印账号标识。
