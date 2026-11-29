"""Read-only access to the versioned curriculum knowledge registry."""
from __future__ import annotations

import json
from pathlib import Path


class RegistryError(ValueError):
    pass


def load_registry(path: str | Path) -> dict:
    try:
        registry = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RegistryError("knowledge registry unavailable or invalid") from exc
    if registry.get("version") != 1 or not isinstance(registry.get("entries"), list):
        raise RegistryError("unsupported knowledge registry schema")
    seen = set()
    for entry in registry["entries"]:
        required = {"id", "name", "module", "difficulty", "priority", "prerequisites",
                    "description", "analogy", "sample_exam_refs", "lesson_ids",
                    "material_refs", "experiment_ids", "question_ids"}
        if not required.issubset(entry):
            raise RegistryError(f"entry missing fields: {entry.get('id', '<unknown>')}")
        if entry["id"] in seen:
            raise RegistryError(f"duplicate knowledge id: {entry['id']}")
        seen.add(entry["id"])
        if not isinstance(entry["question_ids"], list):
            raise RegistryError(f"question_ids must be a list: {entry['id']}")
    return registry


def by_id(registry: dict) -> dict[str, dict]:
    return {entry["id"]: entry for entry in registry["entries"]}


def question_mapping(registry: dict) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for entry in registry["entries"]:
        for qid in entry["question_ids"]:
            result.setdefault(qid, []).append(entry["id"])
    return result
