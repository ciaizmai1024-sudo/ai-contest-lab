import json
import tempfile
import unittest
from pathlib import Path
from tools.courses.build_day00_v06 import RELEASE_ID, build_stage
from shared.course_manifest import verify_checksum


class Day00V06DraftTests(unittest.TestCase):
    def test_builds_three_additive_phases_with_route_summary_and_unpublished_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)
            written,manifest_path=build_stage(stage)
            self.assertEqual(len(written),3)
            self.assertTrue((stage/'README.md').is_file())
            release=stage/'curriculum/releases'/RELEASE_ID
            self.assertTrue((release/'00_今日学习路线.md').is_file())
            self.assertTrue((release/'12_今日知识点总结.md').is_file())
            self.assertTrue((release/'data/day00_demo_scores.csv').is_file())
            doc=json.loads(manifest_path.read_text(encoding='utf-8'))
            entry=doc['releases'][0]
            self.assertFalse(entry['published'])
            self.assertEqual(entry['release_id'],RELEASE_ID)
            self.assertTrue(verify_checksum(entry,str(stage/'curriculum/releases')))
            registry=json.loads((stage/'curriculum/knowledge/registry.json').read_text(encoding='utf-8'))
            points=registry['knowledge_points']
            ids={p['id'] for p in points}
            self.assertGreaterEqual(len(points),30)
            self.assertEqual(entry['knowledge_points'],['Python基础-A数据与容器','Python基础-B流程与函数','Python基础-C文件与对象'])
            self.assertEqual(entry['datasets'],['data/day00_demo_scores.csv'])
            for point in points:
                self.assertEqual(point['teacher_review_status'],'pending')
                self.assertTrue(point['course_refs'],point['id'])
                self.assertTrue(set(point['prerequisites']) <= ids)
                for ref in point['course_refs']:
                    nb=json.loads((release/ref['notebook']).read_text(encoding='utf-8'))
                    cell=next(c for c in nb['cells'] if c['id']==ref['cell_id'])
                    self.assertIn(point['id'],cell.get('metadata',{}).get('ai_contest',{}).get('knowledge_ids',[]))
            phases=[]
            for path in written:
                nb=json.loads(path.read_text(encoding='utf-8'))
                phases.append(nb['metadata']['ai_contest']['phase'])
                self.assertEqual(sum(c['cell_type']=='code' and c['source']=='' for c in nb['cells']),2)
                self.assertFalse(any('____' in c.get('source','') for c in nb['cells'] if c['cell_type']=='code'))
                lesson='\\n'.join(c.get('source','') for c in nb['cells'] if c['cell_type']=='markdown')
                marker={'A':'C语言对照','B':'C语言','C':'C可以用'}[nb['metadata']['ai_contest']['phase']]
                self.assertIn(marker,lesson)
            phase_text={}
            for path in written:
                nb=json.loads(path.read_text(encoding='utf-8'))
                phase_text[nb['metadata']['ai_contest']['phase']] = '\\n'.join(c.get('source','') for c in nb['cells'])
            for token in ['字符串','list','tuple','dict','int','print']:self.assertIn(token,phase_text['A'])
            for token in ['if','range','[::-1]','lambda','return']:self.assertIn(token,phase_text['B'])
            for token in ['DictReader','csv.writer','FileExistsError',"open('x'",'FileNotFoundError','ValueError','class Student','self','__init__','super()']:
                self.assertIn(token,phase_text['C'])
            self.assertNotIn('write_text',phase_text['C'])
            self.assertEqual(phases,['A','B','C'])

    def test_rebuild_is_deterministic_and_preserves_existing_course_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)
            first,_=build_stage(stage)
            hashes=[p.read_bytes() for p in first]
            _,_manifest=build_stage(stage)
            self.assertEqual(hashes,[p.read_bytes() for p in first])
            mapping=json.loads((stage/'legacy_course_id_map.json').read_text(encoding='utf-8'))
            self.assertEqual(mapping['old_day00_release_id'],'day00-python-foundations-v2')
            self.assertIsNone(mapping['existing_day01_day19']['day01-numpy-v1']['v06_replacement_id'])


if __name__=='__main__':unittest.main()
