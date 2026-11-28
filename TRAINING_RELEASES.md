# 训练资源发布记录

| 发布ID | 内容 | 状态 | 学生可见 | 备注 |
|---|---|---|---|---|
| welcome-v2 | 欢迎页/环境说明 | 已发布 | 是 | 首次启动复制到work/ |
| sample-student-m1-v1 | 学生组模块一 Telco 53空样题复刻 | 已发布 | 是 | 合成教学数据；答案留在teacher_resources/ |
| sample-student-m3-v1 | 学生组模块三 OpenCV 8空样题复刻 | 已发布 | 是 | 虚构合成号码；答案留在teacher_resources/ |
| sample-student-m2-v1 | 学生组模块二完整CNN训练流程 | 已发布 | 是 | 32训练图/8测试图均为合成图；两个真实训练生成的state_dict；校验报告reports/v03/sample_student_m2_validation.json |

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
- Day01–Day09: 本轮全部使用当前`run_gates.py`重跑并GATES PASS；manifest记录了对应全套报告SHA256、发布树SHA256和Notebook镜像ID。报告路径为`reports/courses/<release-id>_gates.json`。
- 发布: tools/publish_course.py 写入 curriculum/manifest.json（含 sha256-tree 校验），Hub/门户按 manifest 下发, 不需要重建镜像。
- 端到端: tests/integration/test_course_day.py（下发、不含教师材料、镜像干净、讲解可运行、泄露检查、仅登录即下发）+ test_releases / test_gateway_security / test_session_security / test_locale 共 31 项 PASS。
- 已下发验证: 对现有账号执行backfill后，抽查账号的模块一Day01–Day09目录齐全（账号标识不写入报告）。

## 在线专项练习题库 (V0.2历史基线，2026-11-28)
本段是165题初版历史记录；当前V0.3扩至285题，准确状态和题类配额见下方“专项题库扩充”。
- 学生端 `/practice/`: 按 Day/知识点筛选，输出题/代码填空、即时判分、错题订正与统计; 首次提交后展示答案/讲解。
- `/practice/mistakes`: 个人未订正错题本。`/teacher/practice`: 学生答题次数/正确数/易错题统计。
- 集成测试: `tests/integration/test_practice.py` 9 项 PASS (题库结构、逐题运行、错误答案反向测试、页面登录、错/对提交、错题进出、答案未提前暴露、教师统计)。

## V0.3 OpenCV / PyTorch专项课程 (2026-11-28)

| 发布ID | 模块/内容 | 学生交付 | 质量证据 | 状态 |
|---|---|---|---|---|
| day10-opencv-basics | 模块三 Day10 OpenCV图像基础 | NumPy图像/shape/dtype、imread/imwrite、BGR/RGB、resize、ROI、灰度；合成图 | `reports/courses/day10-opencv-basics_gates.json` 9/9 PASS | 已发布 |
| day11-opencv-morphology | Day11 阈值、形态学、Sobel/Scharr | threshold/OTSU、腐蚀膨胀、OPEN/CLOSE/TOPHAT/BLACKHAT、Sobel CV_32F | 对应报告 9/9 PASS | 已发布 |
| day12-opencv-contours-template | Day12 轮廓、ROI、模板匹配 | findContours、boundingRect、drawContours、matchTemplate、minMaxLoc最佳值方向 | 对应报告 9/9 PASS | 已发布 |
| day13-opencv-card-digits | Day13 OpenCV综合数字识别 | 合成字符分割与真实模板匹配；训练版/函数名/参数/完整补全/限时版 | 对应报告 9/9 PASS；多个合成号码实际识别 | 已发布 |
| day14-pytorch-tensor | 模块二 Day14 Tensor | Tensor创建、shape、索引、reshape、unsqueeze、argmax、device | 对应报告 9/9 PASS | 已发布 |
| day15-pytorch-dataset | Day15 图像数据管线 | PIL/transforms/ImageFolder、80/20 split、DataLoader、batch shape；合成图 | 对应报告 9/9 PASS | 已发布 |
| day16-pytorch-cnn | Day16 CNN形状 | 输入3×200×200、卷积3→12→24、两次池化、24×50×50、Linear 60000 | 对应报告 9/9 PASS | 已发布 |
| day17-pytorch-training | Day17 训练循环 | CrossEntropyLoss、SGD lr=1e-4、五步训练、有限Loss与权重变化 | 对应报告 9/9 PASS；CPU小batch执行 | 已发布 |
| day18-pytorch-save-eval | Day18 eval/保存/加载 | Accuracy、eval/no_grad、state_dict、weights_only、map_location、两个文件名 | 对应报告9/9 PASS | 已发布 |
| day19-pytorch-predict | Day19 单图预测 | 独立predict_image完整函数、RGB、预处理、batch/device、类别与分数 | 对应报告9/9 PASS | 已发布 |
| sample-student-m2-v1 | 学生组模块二端到端CNN样题复刻 | classification.ipynb、4类合成图片32 train/8 test、双state_dict、teacher copy | `reports/v03/sample_student_m2_validation.json` 8检查PASS；CUDA与CPU实际运行 | 已发布 |

Day15示例与模块二样题均明确使用程序合成天气图标，不宣称真实天气数据或准确率。sample-m2的CUDA训练是在RTX3080实际执行（报告可见device/GPU/loss）；CPU副本 clean-kernel也通过。

## 专项题库扩充

| 类别 | 题数 | 验证 |
|---|---:|---|
| NumPy | 25 | 包含于全题库校验 |
| Pandas | 80 | 同上 |
| Matplotlib | 20 | 同上 |
| Seaborn | 20 | 同上 |
| Scikit-learn | 20 | 同上 |
| OpenCV | 50 | `reports/v03/opencv_bank_validation.log`，实际容器运行0失败 |
| PyTorch | 70 | `reports/v03/pytorch_bank_validation.log`，CPU小Tensor实际运行0失败 |
| 总计 | 285 | `full_question_bank_validation.log`: 285/0失败；距300还缺15道NLTK/文本题 |

Portal显式刷新命令：`docker compose exec portal python -m app.cli refresh-question-bank`；本轮加载到PostgreSQL的实际问题数285。
