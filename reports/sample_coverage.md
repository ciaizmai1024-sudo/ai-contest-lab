# 学生组样题覆盖映射（V0.3）

来源：`docs/raw/学生组.txt`与`docs/sample_analysis_student.md`。此表是教学复刻资源与解析步骤的映射，不表示取得了官方原始数据/代码包。详细结构化记录见本目录`sample_coverage.json`。

## 模块一：Telco churn 13步骤

| 样题步骤组 | 课程覆盖 | 状态 |
|---|---|---|
| 1–3 读取/质量/清洗 | Day02/Day03、sample-student-m1-v1 | mapped |
| 4 IQR异常值 | Day04 | mapped |
| 5.1–5.3 特征构造 | Day05 | mapped |
| 6.1–6.7 图表 | Day06/Day07 | mapped |
| 7标签、8One-Hot、9特征/标准化、10相关性、11分布对比、12划分、13随机森林 | Day08/Day09 | mapped |
| 完整强度变式考试 | 尚无45–60实质空的Bank/E-commerce变式卷 | NOT DONE |

覆盖状态：**PARTIAL**；Day09仅为13步骤讲解+短练习，不冒充60–70分钟强度模拟卷。

## 模块二：天气图像分类

| PDF步骤 | 映射 | 状态 |
|---|---|---|
| 2 device | Day14 / sample M2 | PASS |
| 5 ImageFolder/transforms | Day15 / sample M2 | PASS |
| 6 80/20划分 | Day15 / sample M2 | PASS |
| 7 CNN shape/Conv/Pool/Linear/view | Day16 / sample M2 | PASS |
| 8–9 SGD与训练五步 | Day17 / sample M2 | PASS |
| 10评估、11保存 | Day18 / sample M2 | PASS |
| 13 predict_image | Day19 / sample M2 | PASS |
| 14加载和预测 | Day18–19 / sample M2 | PASS |

模块流程**PASS（合成数据限制）**：样题包训练了实际state_dict，GPU与CPU干净内核均执行。四类天气图标完全合成，合成分数不代表真实天气分类性能。

## 模块三：银行卡号/OpenCV步骤

| PDF步骤 | 映射 | 状态 |
|---|---|---|
| 全局反二值化 | 原样题 / Day11 | PASS |
| 外轮廓/CHAIN_APPROX_SIMPLE | Day12–Day13 | PASS |
| ROI/resize | Day10/Day12/Day13 | PASS |
| Top-hat、Sobel CV_32F(dx=1,dy=0,ksize=-1)、Close | Day11 | PASS |
| drawContours、TM_CCOEFF模板匹配 | Day12/Day13 | PASS |

覆盖状态**PASS（合成变式限制）**：程序实际分割和比对虚构字符；没有宣称真实摄像头OCR效果。
