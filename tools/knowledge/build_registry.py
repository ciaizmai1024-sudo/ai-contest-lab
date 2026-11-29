#!/usr/bin/env python3
"""Build deterministic knowledge-point registry and coverage report from the source question bank.

Question IDs remain the primary historical IDs. A topic label is only a first-pass mapping, not
proof that every question tests exactly one competency; review `unmapped` and the generated report.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / "curriculum/question_bank/bank.json"
MANIFEST = ROOT / "curriculum/manifest.json"
MATERIAL_CATALOG = ROOT / "curriculum/materials/catalog.json"
OUTPUT = ROOT / "curriculum/knowledge/registry.json"
REPORT = ROOT / "reports/v05/knowledge_coverage.md"
MODULE_NAMES = {
    "NumPy": "NumPy", "Pandas": "Pandas", "Matplotlib": "Matplotlib",
    "Seaborn": "Seaborn", "sklearn": "Scikit-learn", "OpenCV": "OpenCV",
    "PyTorch": "PyTorch",
}
MATERIAL_SECTIONS = {
    "Python": ["quickstart-python", "practice-120-python"],
    "NumPy": ["quickstart-numpy", "practice-120-numpy"],
    "Pandas": ["quickstart-pandas", "practice-120-pandas"],
    "Matplotlib": ["quickstart-visualization", "practice-120-visualization"],
    "Seaborn": ["quickstart-visualization", "practice-120-visualization"],
    "sklearn": ["quickstart-sklearn", "practice-120-sklearn"],
    "OpenCV": ["quickstart-opencv", "quickstart-card-recognition",
               "practice-120-opencv", "practice-120-card-recognition"],
    "PyTorch": ["quickstart-pytorch", "practice-120-pytorch", "practice-120-cnn"],
}


def topic_id(topic: str) -> str:
    module, _, _ = topic.partition("/")
    prefix = {"sklearn": "sklearn", "NumPy": "numpy", "Pandas": "pandas",
              "Matplotlib": "matplotlib", "Seaborn": "seaborn", "OpenCV": "opencv",
              "PyTorch": "torch"}.get(module, "python")
    digest = hashlib.sha256(topic.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}.topic_{digest}"


def build():
    bank = json.loads(BANK.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    catalog = json.loads(MATERIAL_CATALOG.read_text(encoding="utf-8"))
    valid_material_refs = {c["section_id"] for m in catalog["materials"] for c in m["chapters"]}
    releases = manifest["releases"]
    questions_by_topic: dict[str, list[dict]] = defaultdict(list)
    for q in bank["questions"]:
        topic = q.get("topic", "").strip()
        if not topic or "/" not in topic:
            raise ValueError(f"Question {q.get('id')} has unmappable topic {topic!r}")
        questions_by_topic[topic].append(q)

    courses_by_day_module = defaultdict(list)
    for release in releases:
        if release.get("published"):
            courses_by_day_module[(release.get("module"), release.get("day"))].append(release)

    entries = []
    for topic, questions in sorted(questions_by_topic.items()):
        raw_module = topic.split("/", 1)[0]
        module = MODULE_NAMES.get(raw_module, "Python")
        days = sorted({q["day"] for q in questions})
        lesson_ids = sorted({r["release_id"] for day in days
                             for r in courses_by_day_module.get(("module1" if day <= 9 else
                                 "module3" if 10 <= day <= 13 else "module2", day), [])})
        entries.append({
            "id": topic_id(topic),
            "name": topic.split("/", 1)[1],
            "source_topic": topic,
            "module": module,
            "difficulty": 1 if all(q.get("level") == "基础" for q in questions) else 2,
            "priority": "core" if module in ("NumPy", "Pandas", "OpenCV", "PyTorch", "Scikit-learn") else "supporting",
            "prerequisites": [],
            "description": f"题库现有分类：{topic}。具体教学目标尚待教师审核，不从题目标签推断未记录的能力要求。",
            "analogy": "",
            "sample_exam_refs": [],
            "lesson_ids": lesson_ids,
            "material_refs": MATERIAL_SECTIONS.get(raw_module, []),
            "experiment_ids": [],
            "question_ids": sorted(q["id"] for q in questions),
            "question_count": len(questions),
        })

    invalid_refs = sorted({ref for e in entries for ref in e["material_refs"]} - valid_material_refs)
    if invalid_refs:
        raise ValueError(f"unknown material section refs: {invalid_refs}")

    registry = {"version": 1, "source_bank_version": bank.get("version"),
                "id_strategy": "module.topic_<sha256(source_topic)[:10]>; deterministic, IDs do not replace question IDs",
                "entries": entries}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    all_ids = {q["id"] for q in bank["questions"]}
    mapped_ids = {qid for entry in entries for qid in entry["question_ids"]}
    missing = sorted(all_ids - mapped_ids)
    module_counts = defaultdict(lambda: [0, 0])
    for entry in entries:
        module_counts[entry["module"]][0] += len(entry["question_ids"])
        module_counts[entry["module"]][1] += 1
    lines = ["# 知识点覆盖报告", "", "来源：`curriculum/question_bank/bank.json` 与已发布课程manifest。",
             "映射粒度是题库现有topic标签，不等价于教师审核的能力评价；标签未强行拆成未经验证的函数粒度。",
             "知识点ID由原始topic稳定哈希得到；题目ID和历史作答记录保持不变。",
             "", f"- 原题数：{len(all_ids)}", f"- 已映射题数：{len(mapped_ids)}",
             f"- 未映射题数：{len(missing)}", f"- topic知识点数：{len(entries)}", "",
             "| 模块 | 题目数 | topic知识点数 |", "|---|---:|---:|"]
    for module, (count, topics) in sorted(module_counts.items()):
        lines.append(f"| {module} | {count} | {topics} |")
    lines += ["", "## 待教师审核/补充", "", "- 目前只有题库明确的模块有映射；Python、综合实战、NLTK扩展尚无题库题目映射。",
              "- 无法由题库topic准确推断课程内每个知识点；`lesson_ids`只按题目day与同日已发布release关联。",
              "- `prerequisites`、样题引用、互动实验引用目前留空，不编造关系；教材章节关联按题库模块映射到真实目录章节，页码见materials/catalog.json。",
              "- 学生组/职工组分层还没有可靠的每题元数据，当前不从题目标签猜测竞赛组别。",
              "- 题目答案和教师参考答案不写入本注册表。"]
    if missing:
        lines += ["", "## 未映射题目", "", ", ".join(missing)]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(ROOT)}: {len(entries)} topics, {len(mapped_ids)}/{len(all_ids)} questions mapped")


if __name__ == "__main__":
    build()
