import unittest
from urllib.parse import quote
from portal.app.services.notebook_urls import user_lab_file,user_lab_file_template,user_lab_root


class NotebookUrlTests(unittest.TestCase):
    def test_browser_user_server_paths_do_not_include_hub_prefix(self):
        self.assertEqual(user_lab_root('stu01'),'/user/stu01/lab/tree/')
        relative='模块零/Day00 A/01.ipynb'
        encoded=quote(relative,safe='/')
        self.assertEqual(user_lab_file('stu01',relative),user_lab_root('stu01')+encoded)
        self.assertEqual(user_lab_file_template(relative),'/user/{username}/lab/tree/'+encoded)
        for url in (user_lab_root('stu01'),user_lab_file('stu01','x.ipynb')):
            self.assertNotIn('/hub/user/',url)


if __name__=='__main__':unittest.main()
