"""题库公共结构 (165 题在线专项练习).

两种题型:
  output - 问"这段代码输出什么", 校验时真的在镜像里运行, stdout 必须与答案一致;
  blank  - 代码里有一个或多个 ____, 填入答案后必须能运行 (可带 assert 自检)。
每题都必须自包含: 不读文件、不联网。matplotlib/seaborn 题在 Agg 后端下运行。
"""
import json
import os

PRE = ("import numpy as np\nimport pandas as pd\nimport matplotlib\nmatplotlib.use('Agg')\n"
       "import matplotlib.pyplot as plt\n")


def q(qid, day, topic, kind, code, answer, expected=None, accepted=None, why="", level="基础"):
    assert kind in ("output", "blank"), qid
    if kind == "blank":
        assert "____" in code, f"{qid}: blank question without ____"
    else:
        assert "____" not in code, f"{qid}: output question must not contain ____"
        assert answer, f"{qid}: output question needs the expected stdout"
    return {
        "id": qid, "day": day, "topic": topic, "kind": kind, "level": level,
        "code": code.strip("\n"), "answer": answer,
        "expected": expected, "accepted": accepted or [answer], "why": why,
    }


def write_bank(path, items):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "questions": items}, f, ensure_ascii=False, indent=1)
    return len(items)
