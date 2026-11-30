# V0.6 Notebook自动评卷基线

状态：**PARTIAL**；本轮没有新增评分rubric或执行型runner。

## 当前真实覆盖

- Published manifest：22 releases/132 Notebook entries，19 daily releases+3 sample releases。
- `curriculum/grading/notebooks.json`：4份Day01 AST rubric（25小题、30分）；模板SHA登记。
- AST rule coverage：4/132条manifest Notebook有登记（3.03%）；其余128条未登记。此比例只是manifest registry比例，不是适合自动评分题目的最终分母。
- 执行型判题：**0**。当前worker parse/compare AST，不执行学生Notebook，不检查NumPy/Pandas/OpenCV/PyTorch真实输出或隐藏变式。
- `tools/notebook_grading/coverage_inventory.py`可以独立核manifest/模板hash；新增`tools/courses/audit_curriculum.py`对全部132本做只读结构/内容索引。
- `Day00`三本V0.6草稿未进生产manifest、无评分注册；空白编程题只供自学/人工评阅，不产生自动分数。

## 分类目标与现状

分类目标：讲解型、AST型、执行型、混合型、人工审核型。现有注册仅标记少量AST题，不足以完成所有132本的教学/评分分类。讲解Notebook不应按0分或任务完成数计。

执行型worker尚未设计。本轮没有运行`eval/exec`、没有隐藏数据测试、没有timeout/RAM/PID/output强制终止测试，也没有声称死循环可被终止。正确保存输出不能代替重新执行/参考答案测试。Portal不执行学生代码。

## 必要下一阶段

- 先为讲解型/可评分任务做分类及学生任务目标映射。
- 参考答案单独保存，实际通过隐藏多组输入的正确性测试；学生答案不得利用已保存outputs得分。
- 设计独立低权限执行器（无Docker socket、无DB/教师答案权限、禁止网络、只挂必要测试数据），明确CPU/内存/pids/磁盘/时限/输出上限和清理，并做恶意/死循环测试。
- 逐项运行NumPy/Pandas/OpenCV/PyTorch答案与错误变体；代码结构等价与结果正确分开报告。
- 四用户并发队列、工作进程重启任务恢复、幂等评分和审核路由真实测试未进行。

本轮生产保持不变，执行评分与worker没有部署。
