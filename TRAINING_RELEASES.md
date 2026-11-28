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
| day03-data-cleaning | Day03 数据清洗（文本缺失、replace、to_numeric、dropna、drop） | 01 讲解, 03 函数名(6), 04 参数(6), 05 完整补全(5), 06 错误修复(5), 07 独立实训(6), 08 限时测试(6), README, data/day03_scores.csv, data/day03_telco.csv | 02 教师演示 + 03/04/05/07/08 答案 | 已发布 |
| day04-boolean-iqr | Day04 布尔索引与 IQR 异常值 | 同上结构: 03(5) 04(6) 05(5) 06(5 个错误) 07(5) 08(6), data/day04_money.csv, data/day04_telco_subset.csv | 02 + 各答案 | 已发布 |
| day05-feature-engineering | Day05 特征工程（apply / lambda / map / 派生列） | 03(5) 04(6) 05(5) 06(5) 07(6) 08(6), data/day05_orders.csv, data/day05_customers.csv | 02 + 各答案 | 已发布 |
| day06-matplotlib | Day06 Matplotlib（bar / hist / plot / subplot / savefig） | 03(6) 04(6) 05(5) 06(5) 07(5) 08(5), data/day06_sales.csv | 02 + 各答案 | 已发布 |
| day07-seaborn | Day07 Seaborn（countplot / hue / boxplot / histplot / crosstab / heatmap） | 03(6) 04(9) 05(5) 06(5) 07(6) 08(6), data/day07_telco.csv, data/day07_scores.csv | 02 + 各答案 | 已发布 |
| day08-sklearn | Day08 Scikit-learn（get_dummies / train_test_split / StandardScaler / RandomForest / 特征重要性） | 03(7) 04(7) 05(6) 06(5) 07(8) 08(6), data/day08_customers.csv | 02 + 各答案 + 08_补充_网格搜索入门（教师选学） | 已发布 |
| day09-module1-mock | Day09 模块一 13 步骤综合模拟（清洗→特征→可视化→建模） | 01 讲解(13 步骤全代码), 03(9) 04(10) 05(9) 06(5) 07(14) 08(17 无提示), data/day09_customers.csv(300 行) | 02 教师演示(含数据泄漏对比) + 各答案 | 已发布 |

质量门 (全部在镜像内实跑, 逐天报告见 reports/courses/<发布ID>_gates.log / .json):
- 每天 9 项: 每对(03/04/05/07/08) 空数正确、教师版无空、空位无答案泄露、学生填空版可运行、教师答案版干净内核可运行、填空输出与教师输出一致；错误修复 5 个错误全部真实报错且修正后通过；01 讲解与 02 教师演示可从干净内核执行；跨文件答案泄露检查。
- Day01–Day09: 全部 GATES PASS。Day01/Day02 用当时的检查脚本记录为 PASS（reports/courses/day01-*, day02-*），
  Day03–Day05 在检查脚本升级后重跑仍全部 PASS。
- 发布: tools/publish_course.py 写入 curriculum/manifest.json（含 sha256-tree 校验），Hub/门户按 manifest 下发, 不需要重建镜像。
- 端到端: tests/integration/test_course_day.py（下发、不含教师材料、镜像干净、讲解可运行、泄露检查、仅登录即下发）+ test_releases / test_gateway_security / test_session_security / test_locale 共 31 项 PASS。
- 已下发验证: 对现有账号执行 backfill 后 data/users/<账号>/模块一专项训练/ 下 Day01–Day09 齐全（ stu01/stu02/stu03 抽查）。

## 在线专项练习题库 (2026-11-28)
- curriculum/question_bank/bank.json: **165 题** (NumPy 25 / Pandas 80 / Matplotlib 20 / Seaborn 20 / sklearn 20)。
- 题型: 看代码写输出 83 题、补全一个空 82 题; 每题含唯一/可接受答案、知识点、解释。无外部文件依赖。
- 质量门: `sg docker -c "docker run --rm -v $PWD:/work -w /work -u 1000 -e HOME=/tmp ai-contest-notebook:stable python tools/check_question_bank.py"`
  结果 **165 题 / 0 失败 / 0 未运行, PASS**。反向验证: 故意改错 pd-34 参考答案后，校验器返回 FAIL。
- 学生端 `/practice/`: 按 Day/知识点筛选，输出题/代码填空、即时判分、错题订正与统计; 首次提交后展示答案/讲解。
- `/practice/mistakes`: 个人未订正错题本。`/teacher/practice`: 学生答题次数/正确数/易错题统计。
- 集成测试: `tests/integration/test_practice.py` 9 项 PASS (题库结构、逐题运行、错误答案反向测试、页面登录、错/对提交、错题进出、答案未提前暴露、教师统计)。
