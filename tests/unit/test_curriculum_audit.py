import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from tools.courses.audit_curriculum import audit, classify


class CurriculumAuditTests(unittest.TestCase):
    def test_classification_and_metrics_are_explicit(self):
        self.assertEqual(classify('01_知识点讲解.ipynb'), 'lecture')
        self.assertEqual(classify('03_参数填空.ipynb'), 'parameter_fill')
        self.assertEqual(classify('07_独立实训.ipynb'), 'guided_practice')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            release=root/'day01';release.mkdir()
            nb={'nbformat':4,'cells':[
                {'cell_type':'markdown','source':['会使用 np.array。']},
                {'cell_type':'code','source':['a=np.array([1, 2])\nx=____']}]}
            payload=json.dumps(nb,ensure_ascii=False).encode()
            (release/'01_知识点讲解.ipynb').write_bytes(payload)
            manifest={'releases':[{'release_id':'day01','day':1,'published':True,
                                   'knowledge_points':['array'],'notebooks':['01_知识点讲解.ipynb']}]}
            registry={'notebooks':[{'release_id':'day01','relative_path':'01_知识点讲解.ipynb',
                                    'template_sha256':hashlib.sha256(payload).hexdigest(),
                                    'questions':[{'grader':'ast_statement'}]}]}
            result=audit(manifest,root,registry)
            row=result['daily'][0]
            self.assertEqual(result['published_notebooks'],1)
            self.assertEqual(row['markdown_cells'],1)
            self.assertEqual(row['code_cells'],1)
            self.assertEqual(row['blank_markers'],1)
            self.assertEqual(row['code_blank_markers'],1)
            self.assertEqual(row['markdown_blank_markers'],0)
            self.assertTrue(row['grading_template_sha_matches'])
            self.assertFalse(row['execution_grading_verified'])

    def test_rejects_duplicate_and_escaping_published_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            manifest={'releases':[{'release_id':'day01','published':True,
                                   'notebooks':['x.ipynb','x.ipynb']}]}
            with self.assertRaises(ValueError):
                audit(manifest,root)
            manifest['releases'][0]['notebooks']=['../outside.ipynb']
            with self.assertRaises(ValueError):
                audit(manifest,root)

    def test_rejects_symlinked_release_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); root=base/'releases'; outside=base/'outside'
            root.mkdir();outside.mkdir();(outside/'x.ipynb').write_text('{}')
            (root/'day01').symlink_to(outside,target_is_directory=True)
            manifest={'releases':[{'release_id':'day01','published':True,'notebooks':['x.ipynb']}]}
            with self.assertRaises(ValueError):
                audit(manifest,root)


if __name__=='__main__':
    unittest.main()
