import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RID = "worker-module1-text-preprocess-v2-inline"


class WorkerInlinePlotTests(unittest.TestCase):
    def test_worker_visualization_selects_inline_before_pyplot_and_shows(self):
        manifest = json.loads((ROOT / "curriculum/manifest.json").read_text(encoding="utf-8"))
        entries = {e["release_id"]: e for e in manifest["releases"]}
        self.assertFalse(entries["worker-module1-text-preprocess-v1"]["published"])
        self.assertTrue(entries[RID]["published"])
        self.assertIn("worker", entries[RID]["groups"])
        notebook_path = ROOT / "curriculum/releases" / RID / entries[RID]["notebooks"][0]
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        chart = next("".join(c["source"]) for c in notebook["cells"]
                     if c["cell_type"] == "code" and "plt.subplots(2, 2" in "".join(c["source"]))
        self.assertLess(chart.index('run_line_magic("matplotlib", "inline")'), chart.index("import matplotlib.pyplot as plt"))
        self.assertIn("plt.show()", chart)
        self.assertIn("AI_CONTEST_HEADLESS_TEST", chart)

if __name__ == "__main__":
    unittest.main()
