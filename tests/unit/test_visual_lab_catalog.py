import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

class VisualLabCatalogTests(unittest.TestCase):
    def test_all_32_advanced_default_ui_calculations_render(self):
        if not shutil.which('node'):
            self.skipTest('Node.js required')
        p=subprocess.run(['node',str(ROOT/'tools/visual_lab/check_ui_configs.js')],
                         check=True,capture_output=True,text=True,timeout=10)
        self.assertIn('PASS interactive calculator shim: 40/40',p.stdout)

    def test_routes_and_browser_implementations_have_same_forty_ids(self):
        route=(ROOT/'portal/app/routers/visual_lab.py').read_text(encoding='utf-8')
        numpy=(ROOT/'portal/app/static/visual-lab/numpy-ui.js').read_text(encoding='utf-8')
        advanced=(ROOT/'portal/app/static/visual-lab/advanced-ui.js').read_text(encoding='utf-8')
        route_ids=set(re.findall(r'^\s*\("([a-z0-9-]+)",',route,re.M))
        numpy_ids=set(re.findall(r'^\s*"(numpy-[a-z0-9-]+)":',numpy,re.M))
        advanced_ids=set(re.findall(r'^\s*"((?:pandas|viz|cv|torch)-[a-z0-9-]+)":',advanced,re.M))
        self.assertEqual(len(route_ids),40)
        self.assertEqual(route_ids,numpy_ids|advanced_ids)
        self.assertEqual(len(numpy_ids),8)
        self.assertEqual(len(advanced_ids),32)

if __name__=='__main__':unittest.main()
