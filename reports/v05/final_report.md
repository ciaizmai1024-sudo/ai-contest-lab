# V0.5 阶段性报告（未达到最终验收）

本报告是启动后第一批可验证改动的记录，不代表任务书全部完成。当前仅完成基线盘点和知识点注册首版。

## 已完成

- 基线检查、Git同步、Compose服务只读查看、GPU状态复查、DB pg_dump备份。
- 新增稳定知识点注册表：97个原始题库topic各生成确定性ID；所有285道原题ID映射覆盖；未复制答案；未猜测先修、教材页码、互动实验或样题引用。
- 新增注册表只读Service、构建/覆盖报告工具和5个单元测试。
- 新增8个本地交互NumPy实验（纯JS算法8项测试；容器NumPy 2.2.6 parity通过），并加入登录后`/visual-lab/`页面代码。页面尚未在隔离Portal HTTP/真实浏览器验证。
- 本批代码未部署、不重启生产服务。

## 未完成（核心目标）

电子教材中心、教材上传/阅读位置；其余32个互动实验；≥60知识点的5级训练；隔离执行判题；学生证据模型和教师/学生掌握看板；专项训练布置；独立考试工作目录、自动保存/自动收卷；真实浏览器截图；四人并发验证均未完成。指定教材PDF未在仓库/课程树找到。相关项目状态见 `acceptance_matrix.md` 与各模块报告。

## 测试

- PASS：`python3 -m unittest tests.unit.test_knowledge_registry -v`，5项。
- PASS：纯JS实验算法测试8项；`python3 tools/visual_lab/check_numpy_parity.py`在隔离Notebook镜像中与NumPy 2.2.6逐项比对通过。
- PASS：`python3 -m unittest discover -s tests/unit -v`，67项；Jinja 20个模板解析PASS；Node语法检查PASS。
- NOT RUN：旧集成测试、独立Compose开发栈、真实浏览器、GPU容器、判题worker、考试收卷和四人并发。
- NOT RUN：数据库备份恢复演练（只有压缩dump及校验hash）。

## 生产部署

NOT RUN，且本轮刻意不热更新。用户要求先在开发环境验证成功；目前没有配置/确认专属开发栈。生产服务仍保持本轮开始时运行状态。下一个部署前步骤应先建隔离测试Compose项目和PostgreSQL数据区，验证compose网络、数据路径及Hub/Portal配置不会冲突。
