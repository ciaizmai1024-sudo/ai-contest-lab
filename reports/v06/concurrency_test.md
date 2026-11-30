# V0.6并发测试状态

状态：**PARTIAL / NOT RUN（本轮新增功能未做四人端到端）**。

## 可引用的既有证据（V0.5，不代表本轮通过）

历史隔离Full Compose中曾有4名临时学生并行登录、启动Notebook、保存Contents API文件、练习和Day01 AST提交；工作目录隔离/跨账号403通过。grader串行AST任务；未覆盖执行型评分、隐藏测试、考试收卷或worker扩容。

## 本轮实际运行

- Day00 A/B/C三份新Notebook在单个无网络、1CPU、1GiB容器里各自干净内核顺序执行，0 error output。
- Notebook结构/Day00生成器单元测试为本地单进程测试；没有模拟学生账号、Hub、Contents API并发。
- `workers/notebook_grader`没有被Day00发布流程调用；没有新增四人grade任务压力测试。

## NOT RUN

1. 4人同时启动、保存和执行Day00 A/B/C内容。
2. 4人同时运行执行型隐藏测试、队列退避和失败恢复。
3. PyCharm实际客户端保存同步。
4. 生产DB migration及回滚演练（本轮无生产DB变更）。

不把V0.5的四人部分并发结果扩写成V0.6完整通过。Day00试运行已发布，但本轮没有为生产真实学生做批量回填，也没有修改现有学生目录；Seeder行为只在临时目录中验证。
