# 训练资源发布记录

| 发布ID | 内容 | 状态 | 学生可见 | 备注 |
|---|---|---|---|---|
| welcome-v2 | 欢迎页 / 环境说明 | 已发布 | 是 | 首次启动复制到 work/ |
| sample-student-m3-v1 | 学生组模块三: OpenCV 银行卡号识别 (学生版 8 空 + README, data/) | 已发布 (首次启动下发到 work/学生组样题/模块三_银行卡号识别/) | 是 | 合成卡号 1234 5678 9012 3456 (虚构). 教师答案: teacher_resources/sample-student-m3-v1/ (未发布) |
| sample-student-m1-v1 | 学生组模块一: 电信客户流失分析 样题流程版 A (53 空, 合成数据, 字段与样题一致) | 已发布 (下发到 work/学生组样题/模块一_电信客户分析/) | 是 | 教师答案: teacher_resources/sample-student-m1-v1/ |
| (待做) 模块一 工程规范版 B (训练集拟合标准化器、防数据泄漏) | 说明与对比代码 | 未开始 | 否 | |
| (待做) sample-student-m3 Level 0/1/2/4 | 完整讲解版、函数名填空、参数填空、正式考试版 | 未开始 | 否 | |
| sample-student-m1 | 学生组模块一 | 未发布 | 否 | |
| sample-student-m2 | 学生组模块二 | 未发布 | 否 | |

教师参考答案不在任何学生可访问目录, 存放于 teacher_resources/ (不进入镜像, 不挂载到学生容器)。

## 质量门 (tools/check_notebooks.py, 在镜像内实跑)
sample-student-m3-v1: 8 空 / 无答案泄露 / 教师答案填空后可运行 / 教师版干净内核执行 / 输出一致 -> 6/6 PASS (reports/sprint1/m3_quality_gate.txt)

## 质量门 sample-student-m1-v1 (reports/sprint1/m1_quality_gate.txt)
53 空 / 无答案泄露 / 填空后可运行 / 教师版干净内核执行 (41 单元格, 0 错误) / 输出一致 -> 6/6 PASS
