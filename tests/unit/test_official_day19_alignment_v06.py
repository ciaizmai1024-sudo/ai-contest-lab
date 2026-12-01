import ast
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

class OfficialDay19ApiTests(unittest.TestCase):
    def test_v2_teacher_reference_uses_exact_official_two_argument_index_api(self):
        p=ROOT/'staging/v06/official-sample-alignment/teacher_resources/day19-pytorch-predict-v2/07_独立实训参考答案.ipynb'
        nb=json.loads(p.read_text(encoding='utf-8'))
        sources=[''.join(c.get('source',[])) if isinstance(c.get('source'),list) else c.get('source','')
                 for c in nb['cells'] if c['cell_type']=='code']
        funcs=[]
        for source in sources:
            try:tree=ast.parse(source)
            except SyntaxError:continue
            funcs += [n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name=='predict_image']
        self.assertTrue(funcs)
        for fn in funcs:
            self.assertEqual([a.arg for a in fn.args.args],['image_path','model'])
            self.assertFalse(any(isinstance(n,ast.Name) and n.id in {'confidence','class_names'} for n in ast.walk(fn)))
            self.assertTrue(any(isinstance(n,ast.Return) and isinstance(n.value,ast.Name) and n.value.id=='index' for n in ast.walk(fn)))

    def test_staged_manifest_is_unpublished_and_original_release_exists(self):
        m=json.loads((ROOT/'staging/v06/official-sample-alignment/curriculum/manifest.json').read_text(encoding='utf-8'))
        entry=next(x for x in m['releases'] if x['release_id']=='day19-pytorch-predict-v2')
        self.assertFalse(entry['published'])
        self.assertEqual(entry['quality_gates'][0]['result'],'NOT RUN')
        self.assertTrue((ROOT/'curriculum/releases/day19-pytorch-predict/01_知识点讲解.ipynb').is_file())

    def test_official_student_pdf_specifies_image_path_model_and_index(self):
        text=(ROOT/'docs/raw/学生组.txt').read_text(encoding='utf-8')
        section=text[text.index('步骤 13 封装预测函数'):text.index('步骤 14 预测数据')]
        self.assertIn('image_path',section)
        self.assertIn('model',section)
        self.assertIn('索引值',section)

if __name__=='__main__':unittest.main()
