import unittest
from urllib.parse import parse_qs, urlparse
from portal.app.services.notebook_urls import user_lab_file, user_lab_file_template, user_lab_root


def next_target(url):
    return parse_qs(urlparse(url).query)['next'][0]


class NotebookUrlTests(unittest.TestCase):
    def test_links_spawn_stopped_server_then_open_user_files(self):
        root = user_lab_root('stu01')
        self.assertEqual(next_target(root), '/user/stu01/lab/tree/')
        relative = '模块零/Day00 A/01.ipynb'
        self.assertEqual(next_target(user_lab_file('stu01', relative)),
                         '/user/stu01/lab/tree/' + relative)
        template = user_lab_file_template(relative)
        self.assertIn('{username}', template)
        self.assertEqual(next_target(template.format(username='stu01')),
                         '/user/stu01/lab/tree/' + relative)

    def test_cell_fragment_survives_spawn_redirect_and_no_hub_user_path(self):
        link = user_lab_file('stu01', '课程/plot.ipynb', fragment='id=cell-123')
        self.assertEqual(next_target(link), '/user/stu01/lab/tree/课程/plot.ipynb#id=cell-123')
        self.assertNotIn('/hub/user/', link)
        self.assertTrue(link.startswith('/hub/spawn?next='))

if __name__ == '__main__':
    unittest.main()
