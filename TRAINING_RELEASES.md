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

## 模块一专项训练 (2026 冲刺版, 按 9 天计划)
| 发布ID | 课程 | 学生可见内容 | 教师内容 (隔离) | 状态 |
|---|---|---|---|---|
| day01-numpy-v1 | Day01 NumPy 基础 | 01 讲解, 03 填空(9), 05 错误修复(5), 06 独立实训(5 空), 07 限时测试(6 空), README, data/day01_scores.csv | 02 教师演示, 03/05/06/07 答案 | 已发布 |
| day02-pandas-v1 | Day02 Pandas 基础 | 01 讲解, 03 填空(10), 05 错误修复(5), 06 独立实训(6 空), 07 限时测试(6 空), README, data/day02_students.csv | 02 教师演示, 03/05/06/07 答案 | 已发布 |
| Day03–Day09 | 数据质量、IQR、特征工程、Matplotlib、Seaborn、Scikit-learn、模块一模拟 | - | - | 未开始 |

质量门 (全部在镜像内实跑):
- Day01 / Day02: 三对填空/实训/测试 各 6/6 PASS (tools/check_notebooks.py); 错误修复 5/5 (tools/check_bugfix.py: 错误代码真实报错, 修正代码通过); 跨文件泄露检查 PASS (tools/check_course_release.py); 讲解与教师演示可从干净内核执行。
- 端到端: 新学生登录后 work/模块一专项训练/ 下获得学生文件 (tests/integration/test_course_day.py 5/5 PASS)。
