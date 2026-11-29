# 自动判题状态（第一层与AST对照开发中）

状态：PARTIAL / 执行判题BLOCKED。

## 当前实现

- 原专项练习继续使用现有question bank答案/accepted字符串，不执行学生代码。
- 新增`portal/app/services/grading.py`：对代码填空先以Python `ast.parse(mode="eval")`建立语法树并结构对照，接受合理空格、单双引号与括号排版差异；字符串字面量内部的有效空格不会被归一化。非表达式的旧题答案走保守文本回退。
- AST只解析、不运行代码；没有`eval`/`exec`。输出题仍精确比较保留空格和行内格式。Portal没有挂Docker socket。
- PASS：`tests.unit.test_grading`四项（等价表达式、字符串内部空格和类型不误判、285道bank blank答案保持命中、危险表达式只AST解析不执行/无文件效果）。
- PASS：隔离Full Compose中v05临时学生以`( arange )`回答np-02，Practice HTTP正确判为正确；只在临时DB留测试行为。

## 尚未实现 / 不可宣称

目前没有独立代码判题队列、worker容器、后台job表/幂等恢复、执行测试、执行超时/内存/pids/output限制、隐藏测试隔离、输出/NumPy/Pandas/Torch类型比较、中文异常反馈页面。**不接受也不执行任意Notebook/学生代码作为分数依据。**

任务要求的执行层还需要设计单独worker，Portal仅创建任务；worker需生成临时沙箱容器（无网络、无特权、非root、CPU/RAM/PID/输出限制、严格清理），隐藏判题逻辑不得被学生进程读取。引入任何Postgres job model前必须在隔离DB做迁移/回滚演练。未满足这些条件前，AST这一小层只可用于简单代码填空，不能称三级自动判题已完成。
