import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "portal/app/static/visual-lab/numpy-core.js"
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node.js is required to exercise the browser calculation module")
class BrowserMathTests(unittest.TestCase):
    def run_js(self, expression):
        script = f"const n=require({json.dumps(str(CORE))});const v=({expression});process.stdout.write(JSON.stringify(v));"
        result = subprocess.run([NODE, "-e", script], check=True, capture_output=True, text=True, timeout=5)
        return json.loads(result.stdout)

    def test_shape_and_size(self):
        self.assertEqual(self.run_js("n.shape(2,3)"), {"data":[1,2,3,4,5,6],"shape":[2,3],"ndim":2,"size":6})

    def test_slice_includes_start_excludes_stop_and_supports_negative_step(self):
        self.assertEqual(self.run_js("n.sliceIndices(8,1,5,2)"), [1,3])
        self.assertEqual(self.run_js("n.sliceIndices(4,null,null,-1)"), [3,2,1,0])

    def test_axis_matches_hand_computed_rows_and_columns(self):
        self.assertEqual(self.run_js("n.axis([[1,2,3],[4,5,6]],0,'sum')"), [5,7,9])
        self.assertEqual(self.run_js("n.axis([[1,2,3],[4,5,6]],1,'mean')"), [2,5])

    def test_reshape_preserves_order_and_checks_size(self):
        self.assertEqual(self.run_js("n.reshape([1,2,3,4],2,2)"), [[1,2],[3,4]])
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_js("n.reshape([1,2,3],2,2)")

    def test_nan_and_nanmean(self):
        self.assertEqual(self.run_js("n.missing([12,NaN,18,20])"),
                         {"count":1,"sum":None,"nansum":50,"mean":None,"nanmean":50/3})

    def test_boolean_filter(self):
        self.assertEqual(self.run_js("n.booleanFilter([58,72,90,65,88],60)"),
                         {"mask":[False,True,True,True,True],"selected":[72,90,65,88]})

    def test_argsort_returns_indices_then_values(self):
        self.assertEqual(self.run_js("n.argsort([76,92,68,85],false)"),
                         {"indices":[2,0,3,1],"sorted":[68,76,85,92]})

    def test_csv_delimiter_skip_header_and_quoted_delimiter(self):
        self.assertEqual(self.run_js('n.parseCsv(\'姓名;备注\\n小林;"A;B"\',\';\',true)'), [["小林","A;B"]])


if __name__ == "__main__":
    unittest.main()
