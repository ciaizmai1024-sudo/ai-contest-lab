"""Pure, non-executing AST graders for registered Notebook cells.

This module never imports or executes student code. It compares source ASTs from frozen snapshots to
private expected ASTs supplied by the worker's protected rubric directory.
"""
from __future__ import annotations
import ast
import hashlib
import json


def cell_source(cell: dict) -> str:
    source=cell.get("source","")
    return "".join(source) if isinstance(source,list) else str(source)


def code_content_hash(notebook: dict) -> str:
    """Dedup on executable code and stable cell ids, ignoring outputs and execution counts."""
    payload=[{"id":c.get("id",""),"source":cell_source(c)} for c in notebook.get("cells",[])
             if c.get("cell_type")=="code"]
    raw=json.dumps(payload,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _locate_cell(notebook: dict, question: dict, rubric_question: dict | None = None):
    code_cells=[c for c in notebook.get("cells",[]) if c.get("cell_type")=="code"]
    cell_id=question.get("cell_id")
    exact=[c for c in code_cells if c.get("id")==cell_id] if cell_id else []
    marker=question.get("marker")
    if len(exact)==1 and (not marker or marker in cell_source(exact[0])):
        return exact[0],None
    # Old notebooks may lack cell ids, or a learner may have replaced an entire cell. Fall back
    # only to a unique, explicit prompt marker; never silently use a cell ordinal.
    if marker:
        hits=[c for c in code_cells if marker in cell_source(c)]
        if len(hits)==1:
            return hits[0],None
        return None,"missing_cell" if not hits else "manual_review"
    if len(exact)==1:
        return exact[0],None
    target=(rubric_question or {}).get("target")
    if target:
        hits=[]
        for c in code_cells:
            try:tree=ast.parse(cell_source(c),mode="exec")
            except (SyntaxError,ValueError,TypeError):continue
            if any(isinstance(n,(ast.Assign,ast.AnnAssign)) and
                   any(isinstance(t,ast.Name) and t.id==target for t in
                       (n.targets if isinstance(n,ast.Assign) else [n.target])) for n in ast.walk(tree)):
                hits.append(c)
        if len(hits)==1:return hits[0],None
        return None,"missing_cell" if not hits else "manual_review"
    return None,"missing_cell" if not exact else "manual_review"


def _target_value(cell: dict, question: dict):
    source=cell_source(cell)
    try:
        tree=ast.parse(source,mode="exec")
    except (SyntaxError,ValueError,TypeError):
        return None,"syntax_error"
    target=question.get("target")
    marker=question.get("marker")
    marker_line=0
    if marker:
        lines=source.splitlines()
        marker_lines=[i+1 for i,line in enumerate(lines) if marker in line]
        if len(marker_lines)!=1:
            return None,"manual_review" if len(marker_lines)>1 else "missing_cell"
        marker_line=marker_lines[0]
    if target:
        matches=[]
        for node in ast.walk(tree):
            if isinstance(node,(ast.Assign,ast.AnnAssign)):
                targets=node.targets if isinstance(node,ast.Assign) else [node.target]
                if node.lineno>marker_line and any(isinstance(t,ast.Name) and t.id==target for t in targets):
                    matches.append(node.value)
        if len(matches)!=1:
            return None,"manual_review" if len(matches)>1 else "missing_cell"
        return ast.dump(matches[0],include_attributes=False),None
    if not marker:
        return None,"manual_review"
    lines=source.splitlines()
    statement=next((line.strip() for line in lines[marker_line:] if line.strip() and not line.lstrip().startswith("#")),None)
    if statement is None:
        return None,"missing_cell"
    try:
        parsed=ast.parse(statement,mode="exec")
    except (SyntaxError,ValueError,TypeError):
        return None,"syntax_error"
    if len(parsed.body)!=1:
        return None,"manual_review"
    return ast.dump(parsed.body[0],include_attributes=False),None


def grade_registered_notebook(notebook: dict, definition: dict, private_rubric: dict) -> dict:
    """Grade only the explicitly registered AST questions; no outputs or user code are trusted."""
    if notebook.get("nbformat")!=4 or not isinstance(notebook.get("cells"),list):
        return {"status":"manual_review","score":0,"max_score":definition.get("max_score",0),
                "questions":[],"message":"Notebook格式无效，需教师人工检查。"}
    if private_rubric.get("notebook_id")!=definition.get("notebook_id") or \
       private_rubric.get("template_sha256")!=definition.get("template_sha256") or \
       private_rubric.get("rubric_version")!=definition.get("rubric_version"):
        return {"status":"manual_review","score":0,"max_score":definition.get("max_score",0),
                "questions":[],"message":"评分规则与Notebook模板版本不匹配，需人工检查。"}
    rubrics={q["question_id"]:q for q in private_rubric.get("questions",[])}
    results=[];score=0;maximum=0;manual=False
    for public in definition.get("questions",[]):
        qid=public["question_id"];rule=rubrics.get(qid);points=float(public.get("points",0));maximum+=points
        if rule is None:
            results.append({"question_id":qid,"knowledge_ids":public.get("knowledge_ids",[]),
                            "status":"manual_review","points":0,"max_points":points,
                            "message":"评分规则缺失，需教师检查。"});manual=True;continue
        if rule.get("cell_id")!=public.get("cell_id") or rule.get("grader") not in ("rhs","statement"):
            results.append({"question_id":qid,"knowledge_ids":public.get("knowledge_ids",[]),
                            "status":"manual_review","points":0,"max_points":points,
                            "message":"评分定位配置不匹配，需教师检查。"});manual=True;continue
        cell,problem=_locate_cell(notebook,public,rule)
        if problem:
            status=problem;actual=None
        else:
            actual,problem=_target_value(cell,rule)
            status=problem or "wrong_answer"
        accepted=[]
        for expected in rule.get("expected_sources",[]):
            try:
                parsed=ast.parse(expected,mode="exec" if rule["grader"]=="statement" else "eval")
                if rule["grader"]=="statement":
                    if len(parsed.body)!=1:raise ValueError("expected one statement")
                    node=parsed.body[0]
                else:
                    node=parsed.body
                accepted.append(ast.dump(node,include_attributes=False))
            except (SyntaxError,ValueError,TypeError):
                status="manual_review"
        if actual is not None and accepted:
            status="accepted" if actual in accepted else "wrong_answer"
        if status=="accepted":score+=points
        if status in ("manual_review","missing_cell"):manual=True
        messages={"accepted":"通过","wrong_answer":"答案与评分规则不符，请检查本题。",
                  "syntax_error":"代码语法不完整，请检查括号、引号和运算符。",
                  "missing_cell":"题目单元格无法可靠定位，已转人工检查。",
                  "manual_review":"系统无法可靠判定，已转人工检查。"}
        results.append({"question_id":qid,"knowledge_ids":public.get("knowledge_ids",[]),
                        "status":status,"points":points if status=="accepted" else 0,
                        "max_points":points,"message":messages.get(status,"需人工检查。")})
    status="manual_review" if manual else ("accepted" if score==maximum else "partially_scored" if score else "wrong_answer")
    return {"status":status,"score":score,"max_score":maximum,
            "notebook_id":definition.get("notebook_id"),"release_id":definition.get("release_id"),
            "release_version":definition.get("release_version"),"rubric_version":definition.get("rubric_version"),
            "questions":results,
            "message":"评分依据为代码AST结构，不执行学生代码；复杂语义请教师复核。"}
