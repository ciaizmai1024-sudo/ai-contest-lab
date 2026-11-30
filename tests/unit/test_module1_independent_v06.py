import json
import tempfile
import unittest
from pathlib import Path
from shared.course_manifest import tree_checksum,verify_checksum
from tools.courses.build_module1_independent_v06 import COURSE_SOURCES,TASKS,build


class Module1IndependentDraftTests(unittest.TestCase):
    def test_adds_unscaffolded_tasks_to_all_nine_versioned_staging_releases(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)/'module1-autonomy-v2'
            source_hashes={rid:tree_checksum(str(path))['value'] for rid,path in COURSE_SOURCES.items()}
            entries=build(stage)
            self.assertEqual(source_hashes,{rid:tree_checksum(str(path))['value'] for rid,path in COURSE_SOURCES.items()})
            self.assertEqual(len(entries),9)
            manifest=json.loads((stage/'curriculum/manifest.json').read_text(encoding='utf-8'))
            self.assertEqual(len(manifest['releases']),9)
            for entry in entries:
                self.assertFalse(entry['published'])
                self.assertEqual(entry['quality_gates'][0]['result'],'NOT RUN')
                self.assertTrue(verify_checksum(entry,str(stage/'curriculum/releases')))
                notebook=stage/'curriculum/releases'/entry['release_id']/'09_独立编程.ipynb'
                self.assertTrue(notebook.is_file(),entry['release_id'])
                old_id=entry['release_id'].removesuffix('-v2')
                self.assertTrue((stage/'curriculum/releases'/entry['release_id']/TASKS[old_id][1]).is_file(),entry['release_id'])
                nb=json.loads(notebook.read_text(encoding='utf-8'))
                code=[c for c in nb['cells'] if c['cell_type']=='code']
                self.assertGreaterEqual(len(code),1)
                self.assertTrue(all(c['source']=='' for c in code),entry['release_id'])
                self.assertFalse(any('____' in (''.join(c['source']) if isinstance(c['source'],list) else c['source'])
                                     for c in code))
            mapping=json.loads((stage/'legacy_course_id_map.json').read_text(encoding='utf-8'))
            self.assertEqual(len(mapping['mapping']),9)

    def test_keeps_source_releases_outside_staging_unchanged(self):
        for release_id,source in COURSE_SOURCES.items():
            self.assertTrue((source/'README.md').is_file(),release_id)
            self.assertTrue(source.is_dir(),release_id)
            self.assertIn('data', {p.name for p in source.iterdir()}, release_id)


if __name__=='__main__':unittest.main()
