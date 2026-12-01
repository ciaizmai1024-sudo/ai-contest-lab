import unittest
from pathlib import Path
from portal.app.services.official_alignment import load_alignment,load_module1_points,load_notebook_alignment
ROOT=Path(__file__).resolve().parents[2]

class OfficialAlignmentServiceTests(unittest.TestCase):
    def test_v071_sidecar_contains_all_existing_bank_ids_without_answer_payloads(self):
        bank=__import__('json').loads((ROOT/'curriculum/question_bank/bank.json').read_text(encoding='utf-8'))
        mapping=load_alignment(str(ROOT/'curriculum/question_bank/official_alignment_v0.7.2.json'))
        self.assertEqual(len(mapping),len(bank['questions']))
        self.assertTrue(all('answer' not in item and 'code' not in item for item in mapping.values()))
        self.assertIn(mapping['pd-49']['rating'],{'必考','高频','必要基础','变式强化','扩展','待审核'})
        self.assertEqual(mapping['pd-49']['group'],'student')
        self.assertLess(mapping['np-01']['training_order'],mapping['cv-01']['training_order'])
        self.assertLess(mapping['cv-01']['training_order'],mapping['pt-01']['training_order'])

    def test_notebook_sidecar_ratings_cover_all_published_notebooks_and_cells(self):
        mapping=load_notebook_alignment(str(ROOT/'curriculum/question_bank/notebook_alignment_v0.7.2.json'))
        self.assertEqual(len(mapping),220)
        self.assertTrue(all(row['cells'] and row['primary_rating'] for row in mapping.values()))

    def test_all_53_module1_points_have_notebook_and_cell_links(self):
        points=load_module1_points(str(ROOT/'curriculum/question_bank/official_points_v0.7.2.json'))
        self.assertEqual(len(points),53)
        self.assertTrue(all(p['cell_id'] and p['student_destination'] and p['notebook'] for p in points))

if __name__=='__main__':unittest.main()
