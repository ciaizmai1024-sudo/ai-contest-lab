"""Fail if any student-visible release contains teacher-only material.
Run: python3 tools/check_release_leak.py"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, "curriculum", "releases")
BAD_NAME_TOKENS = ("教师", "答案", "teacher", "answer", "hidden", "评分", "rubric")
problems = []
for dp, dn, fn in os.walk(REL):
    for name in fn + dn:
        low = name.lower()
        if any(t in low for t in BAD_NAME_TOKENS):
            problems.append(f"teacher-like name: {os.path.relpath(os.path.join(dp, name), ROOT)}")
    for name in fn:
        if name.endswith(".ipynb"):
            p = os.path.join(dp, name)
            meta = json.load(open(p, encoding="utf-8")).get("metadata", {}).get("ai_contest", {})
            if meta.get("version") == "teacher":
                problems.append(f"teacher notebook in student release: {os.path.relpath(p, ROOT)}")
            text = open(p, encoding="utf-8").read()
            if "教师版" in text:
                problems.append(f"teacher marker text in student notebook: {os.path.relpath(p, ROOT)}")
print("FAIL" if problems else "PASS", "student releases leak check", problems or "")
sys.exit(1 if problems else 0)
