import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

class OfficialTierMatrixTests(unittest.TestCase):
    def test_every_published_notebook_cell_and_bank_question_has_a_candidate_tier(self):
        matrix=json.loads((ROOT/'reports/v06/official_notebook_tier_matrix.json').read_text(encoding='utf-8'))
        self.assertEqual(matrix['notebook_count'],220)
        self.assertEqual(matrix['bank_question_count'],285)
        allowed={'必考','高频','必要基础','变式强化','扩展','待审核'}
        self.assertTrue(all(c['tier_candidate'] in allowed for n in matrix['notebooks'] for c in n['cells']))
        self.assertTrue(all(q['tier_candidate'] in allowed for q in matrix['question_bank']))
        self.assertTrue(all(n['review_status'].startswith('USER_APPROVED_FOR_V0.7.1') for n in matrix['notebooks']))

    def test_official_sample_53_blank_map_is_one_to_one_to_sample_notebook_cells(self):
        cross=json.loads((ROOT/'reports/v06/student_module1_53_point_mapping.json').read_text(encoding='utf-8'))
        self.assertEqual(len(cross['records']),53)
        self.assertEqual(len({r['cell_id']+':'+str(r['source_line']) for r in cross['records']}),53)
        matrix=json.loads((ROOT/'reports/v06/official_notebook_tier_matrix.json').read_text(encoding='utf-8'))
        n=next(n for n in matrix['notebooks'] if n['release_id']=='sample-student-m1-v1')
        direct=[c for c in n['cells'] if c['tier_candidate']=='必考']
        self.assertEqual(sum(c['blank_count'] for c in direct),53)

if __name__=='__main__':unittest.main()
