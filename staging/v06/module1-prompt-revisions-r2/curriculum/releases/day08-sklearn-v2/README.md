# Day08 · Scikit-learn 建模流程

**今天学什么**：One-Hot 编码（get_dummies）、train_test_split、StandardScaler（只在训练集 fit）、RandomForestClassifier、feature_importances_、相关性热力图。

**重点提醒**：标准化必须在划分之后做，并且只对训练集 `fit`，否则就是数据泄漏。

**顺序（约 4.5 小时）**：01 讲解 → 03 函数名填空 → 04 参数填空 → 05 完整补全 → 06 错误修复 → 07 独立实训（完整建模）→ 08 限时测试。

数据为合成教学数据（34 行，训练一个真实的随机森林模型）。
