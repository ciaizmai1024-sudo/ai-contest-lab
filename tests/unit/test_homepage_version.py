import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class HomepageVersionTests(unittest.TestCase):
    def test_visible_homepage_and_document_title_show_v076(self):
        base=(ROOT/'portal/app/templates/base.html').read_text(encoding='utf-8')
        home=(ROOT/'portal/app/templates/student_home.html').read_text(encoding='utf-8')
        self.assertIn('竞赛实训平台 v0.7.6</title>',base)
        self.assertIn('AI Contest Lab v0.7.6',base)
        self.assertIn('竞赛训练工作台 <span class="pill mute">v0.7.6</span>',home)
if __name__=='__main__':unittest.main()
