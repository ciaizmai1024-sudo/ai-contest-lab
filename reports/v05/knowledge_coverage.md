# 知识点覆盖报告

来源：`curriculum/question_bank/bank.json` 与已发布课程manifest。
映射粒度是题库现有topic标签，不等价于教师审核的能力评价；标签未强行拆成未经验证的函数粒度。
知识点ID由原始topic稳定哈希得到；题目ID和历史作答记录保持不变。

- 原题数：285
- 已映射题数：285
- 未映射题数：0
- topic知识点数：97

| 模块 | 题目数 | topic知识点数 |
|---|---:|---:|
| Matplotlib | 20 | 14 |
| NumPy | 25 | 9 |
| OpenCV | 50 | 12 |
| Pandas | 80 | 33 |
| PyTorch | 70 | 9 |
| Scikit-learn | 20 | 8 |
| Seaborn | 20 | 12 |

## 待教师审核/补充

- 目前只有题库明确的模块有映射；Python、综合实战、NLTK扩展尚无题库题目映射。
- 无法由题库topic准确推断课程内每个知识点；`lesson_ids`只按题目day与同日已发布release关联。
- `prerequisites`、样题引用、互动实验引用目前留空，不编造关系；教材章节关联按题库模块映射到真实目录章节，页码见materials/catalog.json。
- 学生组/职工组分层还没有可靠的每题元数据，当前不从题目标签猜测竞赛组别。
- 题目答案和教师参考答案不写入本注册表。
