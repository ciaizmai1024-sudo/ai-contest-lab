# 学生组样题逐项分析

来源: `references/学生组样题.pdf` (11页PDF, 任务书正文10页), 已用 pdftotext 抽取全文 (`docs/raw/学生组.txt`), 逐项核对。
**声明**: 无官方 task1/2/3.tar 资源包, 本项目的 Notebook/数据/模型均为"依据官方样题PDF任务要求制作的校内功能复刻版", 不是官方原件, 无官方评分程序。

竞赛时间 180 分钟。提交: 桌面新建"座位号"文件夹, 放入三个 ipynb + `截图.docx`; 每个 ipynb 需 Ctrl+S 保存且保留输出。

## PDF 原文中的瑕疵 (复刻时的处理)
| 位置 | 问题 | 处理 |
|---|---|---|
| 模块一标题"自然语言处理技术应用" | 实际内容是 Telco 结构化数据分析; "任务要求"又写"图像数据预处理" | 按实际内容复刻, 平台内标题标注"(原PDF标题: 自然语言处理技术应用)" |
| 步骤6.6 标题"合同类型 vs 流失率" | 内容是 tenure 的 kdeplot, 标题应为"在网时长 vs 流失" | 沿用原编号, 小标题改正并记录 |
| 步骤编号"(7)步骤9" | 编号笔误, 实为步骤9 | 按步骤9 |
| 模块二(2) "train_dataset 和 train_dataset" | 应为 train_dataset 和 test_dataset | 按 test_dataset |
| 模块二 "test_weather.pth" (步骤11保存) vs "weather.pth" (步骤14加载) | 文件名不一致 | 保存同时输出 test_weather.pth, 并复制为 weather.pth; 考试评分接受两者, 见 DECISIONS.md |
| 模块三"礼貌操作" | 应为"礼帽(Top-hat)操作" | 按 MORPH_TOPHAT |
| 模块二步骤 1,3,4,12 | PDF 未列填空 (代码已给) | 复刻时给出完整代码, 不设填空 |
| 模块二(7) ① | 句子不完整("计算预测值与目标值之间") | 按 loss_fn(pred, y) |

## 模块一: 电信客户流失数据分析 (task1, 软件资源 task1.tar)
数据文件名: `WA_Fn-UseC_-Telco-Customer-Churn.csv`。

| 步骤 | 填空 | 要求 | 知识点 | 参考答案 |
|---|---|---|---|---|
| 1 读取 | <1> | read_csv | pandas.read_csv | `pd.read_csv('WA_Fn-UseC_-Telco-Customer-Churn.csv')` |
| | <2> | 形状 | shape | `df.shape` |
| | <3> | 前5行 | head | `df.head()` |
| | <4> | 基本信息 | info | `df.info()` |
| 2 质量 | <1> | 每列缺失数 | isnull().sum() | `df.isnull().sum()` |
| | <2> | 仅显示有缺失的列 | 布尔索引 | `missing[missing > 0]` |
| | <3> | TotalCharges 空串数 | 比较+sum | `(df['TotalCharges'] == ' ').sum()` |
| 3 清洗 | <1> | ' ' 替换 NaN | replace | `df['TotalCharges'].replace(' ', np.nan)` |
| | <2> | 转数值 | to_numeric | `pd.to_numeric(df['TotalCharges'])` |
| | <3> | 删缺失行 | dropna | `df.dropna()` |
| | <4> | 删 customerID | drop axis=1 | `df.drop('customerID', axis=1)` |
| 4 异常值 | <1> | 数值列列表 | list | `['tenure','MonthlyCharges','TotalCharges']` |
| | <2>~<4> | Q1, Q3, IQR | quantile | `df[col].quantile(0.25)` / `0.75` / `Q3-Q1` |
| | <5>,<6> | 上下限 | IQR 规则 | `Q1-1.5*IQR` / `Q3+1.5*IQR` |
| | <7> | 过滤保留正常值 | 布尔索引 | `df[(df[col]>=lower)&(df[col]<=upper)]` |
| 5.1 | <1> | AvgCharges | 列运算 | `df['TotalCharges']/(df['tenure']+1)` |
| 5.2 | <1> | 服务列列表(9个) | list | 见 PDF |
| | <2> | ServiceCount | apply axis=1 | `df[service_cols].apply(lambda r: (r!='No').sum(), axis=1)` |
| 5.3 | <1> | IsLongTerm | apply | `df['Contract'].apply(lambda x: 0 if x=='Month-to-month' else 1)` |
| 6.1 | <1>~<4> | churn_counts, plt.bar, xlabel, ylabel | value_counts, bar | 见 notebook |
| 6.2 | <1>,<2> | hist(figsize=(10,4)), tight_layout | DataFrame.hist | |
| 6.3 | <1> | sns.countplot x=InternetService hue=Churn | seaborn | |
| 6.4 | <1> | sns.boxplot x=Churn y=MonthlyCharges | | |
| 6.5 | <1>,<2> | crosstab(normalize='index'); plot(kind='bar', stacked=True, figsize=(6,4)) | | |
| 6.6 | <1> | kdeplot x=tenure hue=Churn fill=True | | |
| 6.7 | <1> | boxplot x=Churn y=ServiceCount | | |
| 7 | <1> | map({'No':0,'Yes':1}) | map | |
| 8 | <1> | get_dummies(df) | 独热 | |
| 9 | <1>~<4> | X=drop Churn; y; StandardScaler; fit_transform | | |
| 10 | <1>,<2> | corr=pd.DataFrame(X_scaled,columns=X.columns).corr(); heatmap(cmap='coolwarm',center=0) | | |
| 11 | <1>,<2> | hist(bins=30) 前/后 | | |
| 12 | <1>~<3> | test_size=0.2, random_state=42, stratify=y | train_test_split | |
| 13 | <1>~<6> | RandomForestClassifier; fit; feature_importances_; argsort()[-10:]; barh; set_yticks labels | | |

共 13 个步骤组, 合计填空 53 处(含 5.1 等单项)。**不确定事项**: 原 notebook 中 np.argsort 取"前10"是 `[::-1][:10]` 还是 `[-10:]` 未知, 评分接受集合等价(Top10 索引集合相同); random_forest 的 random_state/n_estimators 未给出, 评分不依赖精确值。

## 模块二: 天气图片分类 (task2/classification.ipynb)
| 步骤 | 填空 | 要求 | 知识点 |
|---|---|---|---|
| 2 | <1> | `torch.device("cuda" if torch.cuda.is_available() else "cpu")` | device |
| 5 | <1> | `datasets.ImageFolder(total_datadir, transform=...)` | ImageFolder |
| 6 | <1> | `int(0.8*len(total_data))` | 划分 |
| | <2> | `torch.utils.data.random_split(total_data,[train_size,test_size])` | random_split |
| 7 | <1> | `nn.Conv2d(3,12,kernel_size=5)` | Conv2d |
| | <2> | `nn.MaxPool2d(2)` | MaxPool2d |
| | <3> | `nn.Linear(24*50*50, num_classes)` | 全连接 |
| | <4> | `x.view(-1, 24*50*50)` | view |
| 8 | <1> | `torch.optim.SGD(model.parameters(), lr=1e-4)` | SGD |
| 9 | <1>~<3> | `model(X)`; `optimizer.zero_grad()`; `loss.backward()` (+step 已给) | 训练循环 |
| 10 | <1> | `loss_fn(pred, y)` | 测试 |
| 11 | <1> | `torch.save(model.state_dict(),'test_weather.pth')` | 保存 |
| 13 | 5步 | Image.open → preprocess+unsqueeze(0) → no_grad → torch.max → 返回索引 | 预测函数 |
| 14 | <1>~<3> | load_state_dict(torch.load('weather.pth')); eval(); class_names[predict_image(...)] | 加载与预测 |

**自行设计 (PDF 未给, 标记 U-1)**: PDF 只给出一个 Conv(3→12,5×5)、一个 MaxPool(2×2) 的填空, 但全连接输入为 24×50×50, 说明原网络还有 12→24 的第二卷积层与第二次池化(PDF 未列填空)。复刻版采用:
`Conv2d(3,12,5,padding=2) → ReLU → MaxPool2d(2) → Conv2d(12,24,5,padding=2) → ReLU → MaxPool2d(2) → view(-1,24*50*50) → Linear(24*50*50, num_classes)`,
输入图像 **3×200×200** (200→100→50)。padding=2、输入尺寸、类别数(4类: cloudy/rain/shine/sunrise, 合成/自制数据)均为自行选择, 非官方参数。

## 模块三: 银行卡号检测 (task3/task3.ipynb)
| 填空 | 要求 | 参考答案 |
|---|---|---|
| <1> | tem 全局二值化, 阈值127, 最大255, 翻转 | `cv2.threshold(tem,127,255,cv2.THRESH_BINARY_INV)[1]` |
| <2> | 仅外轮廓, 压缩只留端点 | `cv2.findContours(ref.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)` |
| <3> | roi resize (60,100) | `cv2.resize(roi,(60,100))` |
| <4> | 礼帽(Top-hat) | `cv2.morphologyEx(img, cv2.MORPH_TOPHAT, rectKernel)` |
| <5> | Sobel CV_32F dx=1 dy=0 ksize=-1 | `cv2.Sobel(img, ddepth=cv2.CV_32F, dx=1, dy=0, ksize=-1)` |
| <6> | 闭运算 | `cv2.morphologyEx(img, cv2.MORPH_CLOSE, rectKernel)` |
| <7> | 画全部轮廓, (0,0,255), 宽2 | `cv2.drawContours(tmp, cnts, -1, (0,0,255), 2)` |
| <8> | 相关系数匹配 | `cv2.matchTemplate(img, tem, cv2.TM_CCOEFF)` (评分同时接受 TM_CCOEFF_NORMED) |

不确定事项: 原 notebook 的 kernel 形状/模板图未知, 复刻版采用经典 (9,3) 矩形核 + 合成 OCR-A 风格数字模板与虚构卡号图。
