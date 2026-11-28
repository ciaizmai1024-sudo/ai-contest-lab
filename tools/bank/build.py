"""汇总 165 题 -> curriculum/question_bank/bank.json"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import write_bank  # noqa: E402
import numpy_bank, pandas_bank, mpl_bank, seaborn_bank, sklearn_bank, opencv_bank, pytorch_bank  # noqa: E402

TARGET = {"NumPy": 25, "Pandas": 80, "Matplotlib": 20, "Seaborn": 20, "sklearn": 20, "OpenCV": 50, "PyTorch": 70}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                   "curriculum", "question_bank", "bank.json")


def main():
    groups = {"NumPy": numpy_bank.Q, "Pandas": pandas_bank.Q, "Matplotlib": mpl_bank.Q,
              "Seaborn": seaborn_bank.Q, "sklearn": sklearn_bank.Q, "OpenCV": opencv_bank.Q, "PyTorch": pytorch_bank.Q}
    items, seen = [], set()
    for name, qs in groups.items():
        assert len(qs) == TARGET[name], f"{name}: 应有 {TARGET[name]} 题, 实际 {len(qs)}"
        items.extend(qs)
    for it in items:
        assert it["id"] not in seen, f"重复题号 {it['id']}"
        seen.add(it["id"])
    n = write_bank(os.path.abspath(OUT), items)
    print(f"写入 {n} 题 -> {os.path.relpath(OUT)}")
    print("配额核对:", {k: len(v) for k, v in groups.items()}, "总计", n)


if __name__ == "__main__":
    main()
