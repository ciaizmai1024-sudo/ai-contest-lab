import unittest
from urllib.parse import parse_qs, unquote, urlsplit
from portal.app.services.notebook_urls import clear_hub_cookies, user_lab_file, user_lab_file_template, user_lab_root


def next_target(url, username='stu03'):
    login = urlsplit(url)
    assert login.path == '/hub/login'
    spawn = urlsplit(parse_qs(login.query)['next'][0])
    assert spawn.path == f'/hub/spawn/{username}'
    return urlsplit(parse_qs(spawn.query)['next'][0])


class NotebookUrlTests(unittest.TestCase):
    def test_login_rebinds_account_before_spawn_and_opens_own_work_dir(self):
        self.assertEqual(next_target(user_lab_root('stu03')).path, '/user/stu03/lab/tree/')
        relative = '模块零/Day00 A/01 #?{note}%.ipynb'
        target = next_target(user_lab_file('stu03', relative))
        self.assertEqual(unquote(target.path), '/user/stu03/lab/tree/' + relative)
        self.assertFalse(target.query or target.fragment)
        template = user_lab_file_template(relative)
        self.assertEqual(next_target(template.format(username='stu03')), target)

    def test_cell_fragment_survives_both_redirects(self):
        target = next_target(user_lab_file('stu03', '课程/plot.ipynb', fragment='id=cell-123'))
        self.assertEqual(unquote(target.path), '/user/stu03/lab/tree/课程/plot.ipynb')
        self.assertEqual(target.fragment, 'id=cell-123')

    def test_clear_cookie_uses_hub_and_user_server_paths(self):
        class Response:
            def __init__(self):
                self.cookies = set()

            def delete_cookie(self, name, *, path):
                self.cookies.add((name, path))

        response = Response()
        clear_hub_cookies(response, 'stu03')
        self.assertIn(('jupyterhub-hub-login', '/hub/'), response.cookies)
        self.assertIn(('jupyterhub-session-id', '/'), response.cookies)
        self.assertIn(('jupyterhub-user-stu03', '/user/stu03/'), response.cookies)
        self.assertIn(('_xsrf', '/hub/'), response.cookies)

if __name__ == '__main__':
    unittest.main()
