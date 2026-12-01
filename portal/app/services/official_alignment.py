"""Read-only question-to-official-sample rating metadata (no DB schema change)."""
from __future__ import annotations
import json
import os
from functools import lru_cache
from pathlib import Path

RATINGS=('必考','高频','必要基础','扩展','待审核')

@lru_cache(maxsize=2)
def load_alignment(path: str|None=None) -> dict:
    configured=path or os.environ.get('OFFICIAL_ALIGNMENT_FILE','')
    if not configured:
        bank=os.environ.get('QUESTION_BANK_FILE','')
        configured=str(Path(bank).with_name('official_alignment_v0.7.1.json')) if bank else ''
    if not configured:
        return {}
    try:
        raw=json.loads(Path(configured).read_text(encoding='utf-8'))
        if raw.get('version')!=1 or not isinstance(raw.get('questions'),dict):return {}
        return raw['questions']
    except (OSError,ValueError,TypeError):
        return {}

def question_alignment(qid: str, path: str|None=None) -> dict:
    item=load_alignment(path).get(qid)
    if not isinstance(item,dict):
        return {'rating':'待审核','group':'student','official_point_ids':[],'related_release_ids':[],
                'evidence':'当前未登记官方考点映射'}
    return item

@lru_cache(maxsize=2)
def load_notebook_alignment(path: str|None=None) -> dict:
    configured=path
    if not configured:
        manifest=os.environ.get('CURRICULUM_MANIFEST','')
        configured=str(Path(manifest).parent/'question_bank'/'notebook_alignment_v0.7.1.json') if manifest else ''
    if not configured:return {}
    try:
        data=json.loads(Path(configured).read_text(encoding='utf-8'))
        if data.get('version')!=1 or not isinstance(data.get('notebooks'),dict):return {}
        return data['notebooks']
    except (OSError,ValueError,TypeError):
        return {}

@lru_cache(maxsize=2)
def load_module1_points(path: str|None=None) -> list[dict]:
    configured=path
    if not configured:
        manifest=os.environ.get('CURRICULUM_MANIFEST','')
        configured=str(Path(manifest).parent/'question_bank'/'official_points_v0.7.1.json') if manifest else ''
    if not configured:return []
    try:
        data=json.loads(Path(configured).read_text(encoding='utf-8'))
        if data.get('release')!='v0.7.1' or not isinstance(data.get('records'),list):return []
        return data['records']
    except (OSError,ValueError,TypeError):
        return []
