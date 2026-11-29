# Notebook自动评卷使用指南（V0.5首批Day01）

## 生产状态提醒

本指南描述开发分支的实现；截至当前，该Notebook scanner/学生成绩页尚未部署生产。当前生产可用的Portal版本不显示这些新路由。全量Notebook也没有全部自动评分。

## 开发分支入口

- 学生：`/student/notebooks/` 看支持自动评卷的Notebook、最近保存/成绩；点击JupyterLab工作区继续编辑。
- 某份详情：`/student/notebooks/{notebook_id}` 看题目级结果与历史。
- 评分定义只登记课程release明确的相对路径，不扫描其他个人文件。当前仅Day01的03代码填空、05错误修复、06独立实训、07限时测试，25题合计30分；Day01知识讲解不评分。覆盖范围见`reports/v05/notebook_coverage.md`。

## 保存和检查

worker默认5分钟巡检一次；页面“立即检查/评卷”会把该学生该Notebook加入快速检查队列。检查的是JupyterLab/PyCharm写入学生持久目录的同一文件；浏览器未保存的编辑不可见。文件保存时内容连续1秒未变化才形成快照，outputs/metadata-only变化不会重复执行评分（当前AST服务实际上不执行代码）。

评分页面展示题号、状态、分数和不泄露答案的反馈。cell ID、题目注释标记优先；无法唯一定位转人工复核。快照不覆盖，教师可以在teacher daily progress详情中下载。

## 重要限制

当前评卷基于题目填空单元格的AST表达式/语句匹配，不运行Notebook，不校验实际运行结果或隐藏动态数据测试。不要把AST通过宣称成程序逻辑/Notebook从头到尾运行通过。其他模块Notebook均显示暂未接入自动评分，仍按教师说明人工检查。
