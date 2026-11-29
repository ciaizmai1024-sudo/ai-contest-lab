"""Transparent mastery estimates built only from account-ID-bound independent evidence."""
from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone

WEIGHTS = {"independent_accuracy": 0.30, "advanced_accuracy": 0.25,
           "independent_variants": 0.30, "spaced_review": 0.15}
MIN_DISTINCT_EVIDENCE = 2


def calculate_point(entry: dict, question_by_id: dict, actions: list, reviews: list,
                    now: datetime | None = None, notebook_tasks: list | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    qids = set(entry.get("question_ids", []))
    first = {}
    for action in sorted(actions, key=lambda a: (a.created_at, a.id)):
        if action.qid not in qids or action.action != "submit" or action.independent is not True:
            continue
        first.setdefault(action.qid, action)
    attempts = list(first.values())
    correct = [a for a in attempts if a.correct is True]
    advanced = [a for a in attempts if (q := question_by_id.get(a.qid)) and
                (q.kind == "blank" or q.level != "基础")]
    advanced_correct = [a for a in advanced if a.correct is True]
    mastered_qids = {r.qid for r in reviews if r.qid in qids and r.state == "mastered"}
    reviewed_qids = {r.qid for r in reviews if r.qid in qids and
                     r.state in ("review_passed", "mastered")}
    pending = sum(1 for r in reviews if r.qid in qids and r.state != "mastered" and r.due_at <= now)
    # Notebook grades are displayed as a separate practicum signal. They are NOT independent
    # mastery evidence because the system cannot know whether a learner consulted references.
    per_notebook={};last_notebook=None
    for task in notebook_tasks or []:
        try:payload=json.loads(task.result_json or "{}")
        except (TypeError,json.JSONDecodeError):continue
        qrows=[q for q in payload.get("questions",[]) if entry["id"] in q.get("knowledge_ids",[])
               and q.get("status") not in ("manual_review","missing_cell")]
        if not qrows:continue
        maximum=sum(float(q.get("max_points",0)) for q in qrows)
        if maximum<=0:continue
        pct=100*sum(float(q.get("points",0)) for q in qrows)/maximum
        if task.notebook_id not in per_notebook or pct>per_notebook[task.notebook_id]:
            per_notebook[task.notebook_id]=pct
        if last_notebook is None or (task.finished_at or task.created_at)>(last_notebook[0]):
            last_notebook=(task.finished_at or task.created_at,pct)
    notebook_practice={"notebooks":len(per_notebook),
        "best_percent":round(sum(per_notebook.values())/len(per_notebook),1) if per_notebook else None,
        "last_percent":round(last_notebook[1],1) if last_notebook else None}

    components: dict[str, float | None] = {
        "independent_accuracy": len(correct) / len(attempts) if attempts else None,
        "advanced_accuracy": len(advanced_correct) / len(advanced) if advanced else None,
        "independent_variants": min(len({a.qid for a in correct}) / 2, 1.0) if attempts else None,
        "spaced_review": len(mastered_qids) / len(reviewed_qids) if reviewed_qids else None,
    }
    available_weight = sum(WEIGHTS[k] for k, v in components.items() if v is not None)
    score = (sum(WEIGHTS[k] * v for k, v in components.items() if v is not None) / available_weight
             if len({a.qid for a in attempts}) >= MIN_DISTINCT_EVIDENCE and available_weight else None)
    sufficient = len({a.qid for a in attempts}) >= MIN_DISTINCT_EVIDENCE
    if not sufficient:
        status = "证据不足"
    elif pending:
        status = "有到期复习待验证"
    elif components["spaced_review"] is None:
        status = "复习待验证"
    elif score is not None and score >= .85 and components["independent_variants"] == 1 and components["spaced_review"] >= .75:
        status = "证据支持掌握"
    elif score is not None and score >= .6:
        status = "部分掌握"
    else:
        status = "需要巩固"
    return {
        "id": entry["id"], "name": entry["name"], "module": entry["module"],
        "source_topic": entry.get("source_topic", ""), "score": round(score * 100, 1) if score is not None else None,
        "status": status, "sufficient": sufficient, "independent_questions": len(attempts),
        "independent_correct": len(correct), "assisted_attempts": sum(1 for a in actions
            if a.qid in qids and a.action == "submit" and a.independent is False),
        "hints_or_answers": sum(1 for a in actions if a.qid in qids and
            a.action in ("hint1", "hint2", "hint3", "answer")),
        "pending_reviews": pending, "components": components,
        "notebook_practice": notebook_practice,
    }


def summarize_student(registry: dict, questions: list, actions: list, reviews: list,
                      now: datetime | None = None, notebook_tasks: list | None = None) -> dict:
    question_by_id = {q.qid: q for q in questions}
    points = [calculate_point(e, question_by_id, actions, reviews, now, notebook_tasks)
              for e in registry.get("entries", [])]
    by_module = defaultdict(list)
    for point in points:
        by_module[point["module"]].append(point)
    modules = []
    for module, items in sorted(by_module.items()):
        scored = [p["score"] for p in items if p["score"] is not None]
        modules.append({"name": module, "items": items,
                        "average": round(sum(scored) / len(scored), 1) if scored else None,
                        "evidence_points": len(scored), "total_points": len(items)})
    return {"points": points, "modules": modules,
            "supported_mastery": sum(p["status"] == "证据支持掌握" for p in points),
            "evidence_points": sum(p["sufficient"] for p in points),
            "pending_reviews": sum(p["pending_reviews"] for p in points),
            "independent_questions": sum(p["independent_questions"] for p in points),
            "assisted_attempts": sum(p["assisted_attempts"] for p in points)}
