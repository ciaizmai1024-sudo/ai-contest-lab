"""题库校验器 (在 ai-contest-notebook:stable 镜像内运行).

每题都做三件事:
1) 语法/运行检查: 代码真的在容器里跑一遍 (matplotlib 用 Agg, 不开窗口);
2) output 题: 标准输出必须与记录的答案完全一致;
3) blank 题: 把 ____ 换成参考答案后必须能运行; 若给了 expected, 输出必须一致;
   所有 accepted 备选答案同样要能跑通 (否则门户会误判学生答案)。
用法: python3 tools/check_question_bank.py [bank.json]
"""
import contextlib
import io
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")


def run(code):
    import matplotlib
    matplotlib.use("Agg")
    ns = {}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, "<question>", "exec"), ns)
    import matplotlib.pyplot as plt
    plt.close("all")
    return buf.getvalue().strip()


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "curriculum", "question_bank", "bank.json"))
    ap.add_argument("--topic", help="validate just one topic prefix, e.g. OpenCV or PyTorch")
    args = ap.parse_args()
    path = args.path
    bank = json.load(open(path, encoding="utf-8"))["questions"]
    if args.topic:
        bank = [q for q in bank if q["topic"].split("/", 1)[0] == args.topic]
        if not bank:
            raise SystemExit(f"no questions for topic {args.topic}")
    fails, skipped = [], 0
    for q in bank:
        qid = q["id"]
        try:
            if q["kind"] == "output":
                out = run(q["code"])
                if out != q["answer"].strip():
                    fails.append(f"{qid}: 实际输出 {out!r} != 记录答案 {q['answer']!r}")
            else:
                assert q["code"].count("____") == 1, f"{qid}: 必须恰好一个空, 实际 {q['code'].count('____')}"
                outs = {}
                for alt in dict.fromkeys([q["answer"]] + list(q.get("accepted") or [])):
                    outs[alt] = run(q["code"].replace("____", alt, 1))
                if q.get("expected") is not None:
                    for alt, out in outs.items():
                        if out != q["expected"].strip():
                            fails.append(f"{qid}: 答案 {alt!r} 得到 {out!r}, 期望 {q['expected']!r}")
        except AssertionError as e:
            fails.append(f"{qid}: 断言失败 {e!r}")
        except Exception as e:  # noqa: BLE001
            fails.append(f"{qid}: 运行失败 {type(e).__name__}: {str(e).splitlines()[0][:120]}")
    kinds = {}
    for q in bank:
        kinds[q["kind"]] = kinds.get(q["kind"], 0) + 1
    print(f"题库 {len(bank)} 题 ({kinds}); 失败 {len(fails)}; 未运行 {skipped}")
    for f in fails[:60]:
        print("FAIL", f)
    print("PASS question bank" if not fails else "FAIL question bank")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
