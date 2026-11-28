"""JupyterLab default language = Simplified Chinese. Run:
  sg docker -c "python3 -m unittest -v tests/integration/test_locale.py"
"""
import json
import os
import sys
import unittest
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_phase1 as t  # noqa: E402
import test_unified_env as u  # noqa: E402

PLUGIN = "@jupyterlab/translation-extension:plugin"


class Locale(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        u.prepare()
        if t.container_for(u.CPU_STU):
            t.stop_via_hub(u.CPU_STU)   # restart so the new image/defaults are used
        cls.op = u.spawn(u.CPU_STU)

    def test_01_language_pack_installed_in_image(self):
        out = t.sh("docker run --rm --entrypoint python ai-contest-notebook:stable -c "
                   "\"import jupyterlab_language_pack_zh_CN as m; print('ok', m.__file__)\"").stdout
        self.assertIn("ok", out)

    def test_02_default_locale_is_zh_cn(self):
        url = t.BASE + f"/user/{u.CPU_STU}/lab/api/settings/" + urllib.parse.quote(PLUGIN, safe="")
        with self.op.open(url, timeout=30) as r:
            data = json.loads(r.read().decode())
        # overrides.json changes the schema DEFAULT; "settings" holds only user choices.
        # Effective locale = user choice if set, else schema default.
        user_choice = (data.get("settings") or {}).get("locale")
        schema_default = data["schema"]["properties"]["locale"]["default"]
        effective = user_choice if user_choice is not None else schema_default
        self.assertEqual(effective, "zh_CN", data)

    def test_03_translation_bundle_zh_cn_available(self):
        # The lab front end asks this endpoint for available languages; zh_CN must be listed.
        with self.op.open(t.BASE + f"/user/{u.CPU_STU}/lab/api/translations", timeout=30) as r:
            data = json.loads(r.read().decode())
        self.assertIn("zh_CN", data["data"])

    def test_05_zh_cn_strings_served_to_front_end(self):
        # The translation bundle the front end fetches for zh_CN must contain Chinese UI strings.
        with self.op.open(t.BASE + f"/user/{u.CPU_STU}/lab/api/translations/zh_CN", timeout=30) as r:
            bundle = json.loads(r.read().decode("utf-8"))
        values = set()
        def walk(x):
            if isinstance(x, dict):
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
            elif isinstance(x, str):
                values.add(x)
        walk(bundle["data"])
        self.assertIn("文件", values)
        self.assertTrue(any("笔记本" in v for v in values), "notebook translation missing")

    def test_04_jupyterhub_login_page_untranslated_note(self):
        # JupyterHub 6.x ships no zh_CN UI; the hub login page stays in English (documented).
        with urllib.request.urlopen(t.BASE + "/hub/login", timeout=20) as r:
            self.assertEqual(r.status, 200)


if __name__ == "__main__":
    unittest.main()
