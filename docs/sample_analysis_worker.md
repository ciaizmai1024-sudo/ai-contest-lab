# 职工组样题逐项分析

来源: `references/职工组样题.pdf` (8页, 正文7页), 抽取全文 `docs/raw/职工组.txt`。
**声明**: 无官方 task*.tar, 全部为"依据官方样题PDF任务要求制作的校内功能复刻版"。

## PDF 瑕疵
| 位置 | 问题 | 处理 |
|---|---|---|
| 模块一"任务要求"写"完成图像数据预处理" | 实为文本预处理 | 按文本预处理 |
| 模块一步骤4 ② "移除需要保留的特定单词" | 保留哪些词未给 (推测 not/no 等否定词) | 自行选择 {'not','no','nor'} (U-W1) |
| 模块一步骤4 ③ "默认停用词集合与自定义停用词列表合并" | 自定义列表内容未给 | 自行选择通信领域词如 'please','thanks' (U-W2) |
| 模块二(2)② "将测试集文本转换为特征向量" | 向量化算法未给 | 采用 sklearn TfidfVectorizer(max_features), 训练集 fit, 测试集仅 transform (U-W3) |
| 模块二(3)① 输入特征维度 | 值未给 | = max_features(自选 1000, U-W4) |
| 模块二 数据文件 | 未给文件名, 仅"TSV, 无表头, 指定编码" | 自制合成 `sms_spam.tsv` (label\ttext), utf-8 |

## 模块一: 通信文本预处理 (task1.ipynb), 7 个步骤, 共 35 处填空
| 步骤 | 填空 | 参考答案 | 知识点 |
|---|---|---|---|
| 1 | <1> | `warnings.filterwarnings('ignore')` | warnings |
| | <2> | `os.path.exists(nltk_data_path)` | os.path |
| | <3> | `nltk.data.path.append(nltk_data_path)` | nltk.data |
| | <4> | `random.seed(42)` / `np.random.seed(42)` | 随机种子 |
| | <5> | `customer_service + tech_reports + social_media` | 列表合并 |
| | <6> | `pd.DataFrame(all_data)` | DataFrame |
| | <7> | `df[['id','category','text']].head(10).to_string(index=False)` | to_string |
| 2 | <1> | `df['text'].apply(lambda x: len(x.split()))` | split |
| | <2> | `df.drop_duplicates(subset='text', keep='first')` | 去重 |
| | <3> | `df.isnull().sum()` | 缺失 |
| | <4> | `df['text'].fillna('')` | fillna |
| | <5> | `df['text'].str.lower()` | str.lower |
| 3 | <1>,<2> | `word_tokenize(s)` / `sent_tokenize(s)` | NLTK 分词 |
| 4 | <1> | `set(stopwords.words('english'))` | 停用词 |
| | <2> | `stop_words - keep_words` | 集合差 |
| | <3> | `custom_stop | extra_words` | 集合并 |
| 5 | <1>~<4> | `PorterStemmer()`; `stemmer.stem(w)`; `WordNetLemmatizer()`; `df['tokens_stemmed'].copy()` | 词干/词形 |
| 6 | <1> | `list(zip(*[tokens[i:] for i in range(n)]))` | N-gram |
| | <2> | `all_ngrams.extend(ngrams)` | extend |
| 7 | <1> | `plt.subplots(2,2,figsize=(14,10))` | subplots |
| | <2> | `df['category'].value_counts()` | |
| | <3> | `ax.pie(counts, labels=counts.index, autopct='%1.1f%%')` | pie |
| | <4> | `plt.tight_layout()` | |
| | <5> | `df.to_csv('telecom_preprocessed_data.csv', index=False, encoding='utf-8')` | to_csv |
| | <6> | `df.head()` | |

数据: 自制合成英文通信文本(NLTK 英文工具), 类别 客服对话/技术报告/社交媒体 (category 值使用英文标签 customer_service/technical_report/social_media, 并在 README 给出中文对照), 含故意重复与空值。NLTK 资源 punkt/punkt_tab/stopwords/wordnet/omw-1.4 需预装于镜像 `/usr/share/nltk_data`。

## 模块二: 垃圾短信分类 (task2/task2.ipynb), 步骤2~7, 共 19 处填空
| 步骤 | 填空 | 要求 | 知识点 |
|---|---|---|---|
| 2 | <1> | `pd.read_csv(f, sep='\t', header=None, encoding='utf-8')` | read_csv 参数 |
| | <2> | 去多余空格: `' '.join(text.split())` 或 str.strip | 文本清理 |
| | <3> | `set(stopwords.words('english'))` | 停用词 |
| 3 | <1> | `class SpamDataset(Dataset): __init__(self, X, y, max_features)` | Dataset |
| | <2> | `vectorizer.transform(X_test_text).toarray()` | 向量化 |
| | <3> | `DataLoader(train_ds, batch_size=..., shuffle=True, num_workers=0)` | DataLoader |
| | <4> | 同上 shuffle=False | |
| 4 | <1> | `Net(input_dim, 1024)` | 隐藏层 1024 |
| | <2> | `StepLR(optimizer, step_size=10, gamma=0.7)` | 调度器 |
| | <3> | `next(iter(train_loader))` | iter/next |
| 5 | <1> | `model.train()` | |
| | <2> | `optimizer.zero_grad(); outputs = model(X); loss = criterion(outputs, y)` (三行) | |
| | <3> | `_, predicted = torch.max(outputs, 1)` | |
| | <4> | `correct += (predicted == y).sum().item()` | |
| | <5> | `scheduler.step()` | |
| 6 | <1> | `confusion_matrix(y_true, y_pred)` | |
| | <2> | `roc_auc_score(y_true, y_prob)` (正类概率) | ROC-AUC |
| | <3> | `X_test[:len(y_true)]` | 切片 |
| 7 | <1> | `' '.join(tokens)` | join |
| | <2> | `torch.tensor(vec, dtype=torch.float32).to(device)` | tensor/device |

## 模块三
与学生组模块三的 8 处填空相同 (PDF 文字逐项一致)。复刻上共用同一套 OpenCV 资源, 但在平台中建立两个独立考试实例 (SAMPLE-STUDENT / SAMPLE-WORKER) 分别记录成绩。
