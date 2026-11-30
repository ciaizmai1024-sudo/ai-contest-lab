#!/usr/bin/env python3
"""Structural/content inventory for published curriculum Notebooks (read-only, no execution).

Run from any directory:
    python3 tools/courses/audit_curriculum.py [--json]
This audits files listed by the published manifest. It does not claim that a heuristic review
proves teaching correctness, nor does it execute notebook cells.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
BLANK = re.compile(r"____")
API_PATTERNS = {
    "np.genfromtxt": r"\bnp\s*\.\s*genfromtxt\b",
    "np.nan_to_num": r"\bnp\s*\.\s*nan_to_num\b",
    "np.nanmean": r"\bnp\s*\.\s*nanmean\b",
    "np.isnan": r"\bnp\s*\.\s*isnan\b",
    "np.argsort": r"\bnp\s*\.\s*argsort\b",
    "slice.step=-1": r"\[\s*::\s*-\s*1\s*\]",
    "genfromtxt.delimiter": r"\bdelimiter\s*=",
    "genfromtxt.skip_header": r"\bskip_header\s*=",
    "pandas.read_csv": r"\bread_csv\s*\(",
    "pandas.to_numeric": r"\bto_numeric\s*\(",
    "pandas.dropna": r"\bdropna\s*\(",
    "pandas.apply": r"\.apply\s*\(",
    "cv2.findContours": r"\bcv2\s*\.\s*findContours\s*\(",
    "cv2.matchTemplate": r"\bcv2\s*\.\s*matchTemplate\s*\(",
    "torch.Conv2d": r"\bnn\s*\.\s*Conv2d\s*\(",
    "torch.Linear": r"\bnn\s*\.\s*Linear\s*\(",
    "torch.CrossEntropyLoss": r"\bCrossEntropyLoss\s*\(",
    "torch.SGD": r"\bSGD\s*\(",
    "torch.backward": r"\.backward\s*\(",
    "python.lambda": r"\blambda\b",
    "python.list_comprehension": r"\[[^\n]*\bfor\b[^\n]*\]",
    "python.range": r"\brange\s*\(",
    "python.class": r"^\s*class\s+\w+",
    "python.super": r"\bsuper\s*\(",
    "np.array": r"\bnp\s*\.\s*array\s*\(",
    "np.arange": r"\bnp\s*\.\s*arange\s*\(",
    "np.linspace": r"\bnp\s*\.\s*linspace\s*\(",
    "np.reshape": r"\.reshape\s*\(",
    "np.sum.axis": r"\.sum\s*\([^)]*axis\s*=",
    "pandas.drop_duplicates": r"\bdrop_duplicates\s*\(",
    "pandas.fillna": r"\bfillna\s*\(",
    "pandas.groupby": r"\bgroupby\s*\(",
    "pandas.value_counts": r"\bvalue_counts\s*\(",
    "pandas.quantile": r"\bquantile\s*\(",
    "pandas.loc": r"\.loc\s*\[",
    "pandas.iloc": r"\.iloc\s*\[",
    "pandas.astype": r"\.astype\s*\(",
    "sklearn.train_test_split": r"\btrain_test_split\s*\(",
    "sklearn.StandardScaler": r"\bStandardScaler\s*\(",
    "sklearn.RandomForestClassifier": r"\bRandomForestClassifier\s*\(",
    "cv2.imread": r"\bcv2\s*\.\s*imread\s*\(",
    "cv2.cvtColor": r"\bcv2\s*\.\s*cvtColor\s*\(",
    "cv2.threshold": r"\bcv2\s*\.\s*threshold\s*\(",
    "cv2.morphologyEx": r"\bcv2\s*\.\s*morphologyEx\s*\(",
    "cv2.Sobel": r"\bcv2\s*\.\s*Sobel\s*\(",
    "torch.DataLoader": r"\bDataLoader\s*\(",
    "torch.random_split": r"\brandom_split\s*\(",
    "torch.ImageFolder": r"\bImageFolder\s*\(",
    "torch.save": r"\btorch\s*\.\s*save\s*\(",
    "torch.load": r"\btorch\s*\.\s*load\s*\(",
}
API_MENTIONS = {
    "np.array": r"array", "np.arange": r"arange", "np.linspace": r"linspace",
    "np.reshape": r"reshape", "np.sum.axis": r"sum", "np.genfromtxt": r"genfromtxt",
    "np.nan_to_num": r"nan_to_num", "np.nanmean": r"nanmean", "np.isnan": r"isnan",
    "np.argsort": r"argsort", "slice.step=-1": r"(?:\[::\s*-1\]|step\s*=\s*-1)",
    "genfromtxt.delimiter": r"delimiter", "genfromtxt.skip_header": r"skip_header",
    "pandas.read_csv": r"read_csv", "pandas.to_numeric": r"to_numeric",
    "pandas.dropna": r"dropna", "pandas.apply": r"apply",
    "pandas.drop_duplicates": r"drop_duplicates", "pandas.fillna": r"fillna",
    "pandas.groupby": r"groupby", "pandas.value_counts": r"value_counts",
    "pandas.quantile": r"quantile", "pandas.loc": r"loc", "pandas.iloc": r"iloc",
    "pandas.astype": r"astype", "python.lambda": r"lambda",
    "python.list_comprehension": r"列表推导|list comprehension", "python.range": r"range",
    "python.class": r"class", "python.super": r"super",
    "sklearn.train_test_split": r"train_test_split", "sklearn.StandardScaler": r"StandardScaler",
    "sklearn.RandomForestClassifier": r"RandomForestClassifier",
    "cv2.cvtColor": r"cvtColor", "cv2.imread": r"imread", "cv2.threshold": r"threshold",
    "cv2.findContours": r"findContours", "cv2.matchTemplate": r"matchTemplate",
    "cv2.morphologyEx": r"morphologyEx", "cv2.Sobel": r"Sobel",
    "torch.Conv2d": r"Conv2d", "torch.Linear": r"Linear",
    "torch.CrossEntropyLoss": r"CrossEntropyLoss", "torch.SGD": r"SGD",
    "torch.backward": r"backward", "torch.DataLoader": r"DataLoader",
    "torch.random_split": r"random_split", "torch.ImageFolder": r"ImageFolder",
    "torch.save": r"torch\.save", "torch.load": r"torch\.load",
}


def source(cell: dict) -> str:
    value = cell.get("source", "")
    return "".join(value) if isinstance(value, list) else str(value)


def classify(filename: str) -> str:
    if "知识点讲解" in filename or "讲解" in filename:
        return "lecture"
    if "函数名" in filename:
        return "function_fill"
    if "参数填空" in filename:
        return "parameter_fill"
    if "完整代码" in filename:
        return "full_code_fill"
    if "错误修复" in filename:
        return "bugfix"
    if "实训" in filename:
        return "guided_practice"
    if "限时" in filename:
        return "timed_test"
    if "代码填空" in filename:
        return "legacy_mixed_fill"
    return "other"


def _safe_file(releases_root: Path, release_id: str, relative: str) -> Path:
    rid = PurePosixPath(release_id)
    rel = PurePosixPath(relative)
    if (rid.is_absolute() or len(rid.parts) != 1 or rid.parts[0] in ("", ".", "..")
            or "\\" in release_id or rel.is_absolute() or not rel.parts
            or any(part in ("", ".", "..") for part in rel.parts) or "\\" in relative):
        raise ValueError(f"unsafe manifest path: {release_id!r}/{relative!r}")
    root = releases_root.resolve()
    candidate = releases_root / release_id
    safe = not candidate.is_symlink()
    for part in rel.parts:
        candidate = candidate / part
        safe = safe and not candidate.is_symlink()
    try:
        candidate.resolve(strict=False).relative_to(root)
    except ValueError as exc:
        raise ValueError(f"manifest path escapes releases root: {relative!r}") from exc
    if not safe:
        raise ValueError(f"symlink in published release path: {release_id}/{relative}")
    return candidate


def _unexplained_api_candidates(rows: list[dict]) -> list[dict]:
    """Heuristic: code usage in exercises without an exact Markdown API mention in any earlier/same lesson."""
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        if row.get("day") and row.get("release_id", "").startswith("day"):
            grouped.setdefault(row["release_id"], []).append(row)
    ordered = sorted(grouped.items(), key=lambda item: next(
        (row.get("day", 0) for row in item[1]), 0))
    explained: dict[str, bool] = {name: False for name in API_PATTERNS}
    candidates: dict[str, dict] = {}
    for release_id, release_rows in ordered:
        lecture = next((row for row in release_rows if row["role"] == "lecture"), None)
        if lecture is None:
            continue
        current_md = lecture["lecture_markdown_mentions"]
        uses = {name: any(row["role"] != "lecture" and row["code_uses"].get(name)
                          for row in release_rows) for name in API_PATTERNS}
        for name, used in uses.items():
            if used and not explained[name] and not current_md.get(name):
                item = candidates.setdefault(name, {"api": name, "first_course_use": release_id,
                                                     "uses": []})
                item["uses"].append(release_id)
        for name, mentioned in current_md.items():
            explained[name] = explained[name] or mentioned
    return [candidates[name] for name in sorted(candidates)]


def audit(manifest: dict, releases_root: Path, grading_registry: dict | None = None) -> dict:
    rows: list[dict] = []
    seen: set[tuple[str, str]] = set()
    published = [r for r in manifest.get("releases", []) if r.get("published")]
    for release in published:
        rid = release.get("release_id", "")
        if not isinstance(rid, str):
            raise ValueError("release_id must be text")
        for name in release.get("notebooks", []):
            if not isinstance(name, str):
                raise ValueError(f"notebook path must be text in {rid}")
            key = (rid, name)
            if key in seen:
                raise ValueError(f"duplicate published notebook: {key}")
            seen.add(key)
            path = _safe_file(releases_root, rid, name)
            if not path.is_file():
                rows.append({"release_id": rid, "day": release.get("day"), "title": release.get("title", ""),
                             "notebook": name, "role": classify(name), "exists": False})
                continue
            try:
                nb = json.loads(path.read_text(encoding="utf-8"))
                cells = nb.get("cells", [])
                if nb.get("nbformat") != 4 or not isinstance(cells, list):
                    raise ValueError("invalid nbformat4 notebook")
            except (json.JSONDecodeError, UnicodeDecodeError, AttributeError) as exc:
                raise ValueError(f"invalid notebook JSON: {path}") from exc
            md = [source(c) for c in cells if c.get("cell_type") == "markdown"]
            code = [source(c) for c in cells if c.get("cell_type") == "code"]
            all_source = "\n".join(md + code)
            markdown_blanks = sum(len(BLANK.findall(text)) for text in md)
            code_blanks = sum(len(BLANK.findall(text)) for text in code)
            role = classify(name)
            rows.append({
                "release_id": rid, "day": release.get("day"), "title": release.get("title", ""),
                "notebook": name, "role": role, "exists": True,
                "markdown_cells": len(md), "code_cells": len(code),
                "blank_markers": len(BLANK.findall(all_source)),
                "code_blank_markers": code_blanks, "markdown_blank_markers": markdown_blanks,
                "lecture_markdown_mentions": {key: bool(re.search(API_MENTIONS.get(key, pattern), "\n".join(md), re.I))
                                               for key, pattern in API_PATTERNS.items()},
                "code_uses": {key: bool(re.search(pattern, "\n".join(code), re.I))
                              for key, pattern in API_PATTERNS.items()},
                "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            })
    registry_entries = (grading_registry or {}).get("notebooks", [])
    registered = {}
    for definition in registry_entries:
        key = (definition.get("release_id"), definition.get("relative_path"))
        if key in registered:
            raise ValueError(f"duplicate grading registry entry: {key}")
        registered[key] = definition
    published_keys = {(row["release_id"], row["notebook"]) for row in rows}
    orphan_registry_entries = sorted(set(registered) - published_keys)
    for row in rows:
        d = registered.get((row["release_id"], row["notebook"]))
        row["grading_registered"] = d is not None
        row["grader_types"] = sorted({q.get("grader", "") for q in d.get("questions", [])}) if d else []
        row["execution_grading_verified"] = False
        if d:
            row["grading_template_sha_matches"] = row.get("file_sha256") == d.get("template_sha256")
    daily = [r for r in rows if isinstance(r.get("day"), int) and r.get("day", 0) > 0
             and r.get("release_id", "").startswith("day")]
    by_role: dict[str, dict[str, int]] = {}
    for row in rows:
        x = by_role.setdefault(row["role"], {"files": 0, "markdown_cells": 0, "code_cells": 0,
                                              "code_blank_markers": 0, "markdown_blank_markers": 0})
        x["files"] += 1
        x["markdown_cells"] += row.get("markdown_cells", 0)
        x["code_cells"] += row.get("code_cells", 0)
        x["code_blank_markers"] += row.get("code_blank_markers", 0)
        x["markdown_blank_markers"] += row.get("markdown_blank_markers", 0)
    return {
        "published_releases": len(published), "published_notebooks": len(rows),
        "missing_notebooks": sum(not r.get("exists", False) for r in rows),
        "daily_releases": len({r["release_id"] for r in daily}),
        "unique_manifest_knowledge_labels": len({k for x in published for k in x.get("knowledge_points", [])}),
        "manifest_knowledge_label_occurrences": sum(len(x.get("knowledge_points", [])) for x in published),
        "registered_notebooks": sum(r.get("grading_registered", False) for r in rows),
        "orphan_registry_entries": orphan_registry_entries,
        "unexplained_api_candidates": _unexplained_api_candidates(rows),
        "execution_grading_verified": 0,
        "by_role": by_role,
        "daily": sorted(daily, key=lambda r: (r.get("day") or 0, r["release_id"], r["notebook"])),
        "all": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit every Notebook's structural audit")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "curriculum/manifest.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "curriculum/grading/notebooks.json").read_text(encoding="utf-8"))
    result = audit(manifest, ROOT / "curriculum/releases", registry)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"published releases={result['published_releases']} notebooks={result['published_notebooks']} missing={result['missing_notebooks']}")
    print(f"daily releases={result['daily_releases']} manifest knowledge labels={result['unique_manifest_knowledge_labels']} "
          f"(occurrences={result['manifest_knowledge_label_occurrences']})")
    for role, counts in sorted(result["by_role"].items()):
        print(f"{role}: {counts}")
    print(f"grading registrations={result['registered_notebooks']} execution verified={result['execution_grading_verified']}")
    print(f"lecture-API review candidates={len(result['unexplained_api_candidates'])} "
          "(heuristic; see --json and confirm manually)")
    print("This is structural evidence, not a teacher approval or proof of rubric correctness.")


if __name__ == "__main__":
    main()
