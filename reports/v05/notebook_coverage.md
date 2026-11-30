# 已发布Notebook自动评卷覆盖

清点`curriculum/manifest.json`所有published release：22个release、132个Notebook入口。学生电子教材附赠的10份Notebook不属于manifest课程Notebook，另计，不在本评卷分母。

当前`curriculum/grading/notebooks.json`登记Day01四份评分Notebook：

| Release | Notebook | 题目 | 分值 | rubric |
|---|---|---:|---:|---|
| `day01-numpy-v1` | `03_代码填空.ipynb` | 9 | 9 | AST cell/marker/assignment，rubric v2 |
| `day01-numpy-v1` | `05_错误修复.ipynb` | 5 | 5 | AST稳定cell id/target，rubric v2 |
| `day01-numpy-v1` | `06_独立实训.ipynb` | 5 | 10 | AST多分值表达式，rubric v2 |
| `day01-numpy-v1` | `07_限时测试.ipynb` | 6 | 6 | AST稳定cell id/题号，rubric v2 |
| `day01-numpy-v1` | `01_知识点讲解.ipynb` | — | — | 教学阅读，不评分 |

coverage `4/132 = 3.03%`已登记AST判分；其余128份暂未配置。可运行 `python3 tools/notebook_grading/coverage_inventory.py` 重现清点，或加 `--json` 查看逐本状态。该工具检查已发布条目、重复/非法路径及登记模板SHA，不验证rubric教学正确性，也不将未评分的讲解文件自动认作可评分题。day01教案Lecture notebook以学生解释/运行参考代码为主，无单独评分题，不属于自动可评分notebook。

每条definition包含notebook_id/release_id/version/relative_path/template SHA/rubric version/question ID/cell id+marker/knowledge_id/points/grader/test ref。公开metadata无expected答案；答案源码在本地忽略的`teacher_resources/grading/`内，worker只读挂载。

本阶段仅AST表达式/statement结构判分，不运行Cell、不信任旧outputs，也不检查生成图/运行时变量实际语义；执行型评分覆盖率当前为0/132。支持率不是课程完成率或掌握率。

## 2026-11-30 V0.6 Day00试运行后更新
Day00 V3增加3份未评分Python基础Notebook，目前manifest为23个published release/135条Notebook。评分registry仍只有旧Day01四份AST规则（4/135，2.96%）；Day00无grader，执行型评分仍0。V2早期预览已撤回；无真实学生Home批量回填。详见`reports/v06/deployment_smoke.md`。
