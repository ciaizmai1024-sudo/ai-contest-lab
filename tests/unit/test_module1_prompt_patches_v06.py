import io
import json
import tempfile
import tokenize
import unittest
from pathlib import Path
from shared.course_manifest import verify_checksum
from tools.courses.build_module1_prompt_patches_v06 import COURSES, ROOT, build_all


def code_tokens(nb_path):
    nb=json.loads(Path(nb_path).read_text(encoding='utf-8'))
    out=[]
    for cell in nb['cells']:
        if cell['cell_type']!='code':continue
        source=''.join(cell['source']) if isinstance(cell['source'],list) else cell['source']
        toks=tokenize.generate_tokens(io.StringIO(source).readline)
        out.extend((t.type,t.string) for t in toks if t.type not in (tokenize.COMMENT,tokenize.NL,tokenize.NEWLINE,tokenize.ENDMARKER))
    return out


class Module1PromptPatchTests(unittest.TestCase):
    def test_creates_six_unpublished_versioned_releases_without_code_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)/'module1-prompts'
            entries=build_all(stage)
            self.assertEqual(len(entries),len(COURSES))
            manifest=json.loads((stage/'curriculum/manifest.json').read_text(encoding='utf-8'))
            self.assertEqual(len(manifest['releases']),len(COURSES))
            old_manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
            old_by_id={r['release_id']:r for r in old_manifest['releases']}
            for entry in entries:
                self.assertFalse(entry['published'])
                self.assertEqual(entry['quality_gates'][0]['result'],'NOT RUN')
                self.assertTrue(verify_checksum(entry,str(stage/'curriculum/releases')))
                old_id=entry['release_id'].removesuffix('-v2')
                self.assertEqual(entry['notebooks'],sorted(entry['notebooks']))
                for old_file,new_file in COURSES[old_id]['replacements'].items():
                    source=ROOT/'curriculum/releases'/old_id/old_file
                    revised=stage/'curriculum/releases'/entry['release_id']/old_file
                    self.assertEqual(code_tokens(source),code_tokens(revised),f'{old_id}/{old_file}')
                self.assertEqual(old_by_id[old_id]['published'], old_id not in {'day06-matplotlib','day07-seaborn','day08-sklearn'})

    def test_day08_preambles_and_manifest_are_versioned_staging_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)/'stage';build_all(stage)
            root=stage/'curriculum/releases/day08-sklearn-v2'
            nb=json.loads((root/'04_参数填空.ipynb').read_text(encoding='utf-8'))
            text='\n'.join(''.join(c['source']) if isinstance(c['source'],list) else c['source']
                            for c in nb['cells'] if c['cell_type']=='markdown')
            self.assertIn('test_size=0.3',text)
            self.assertIn('n_estimators=120',text)
            self.assertFalse(json.loads((stage/'curriculum/manifest.json').read_text())['releases'][0]['published'])


if __name__=='__main__':unittest.main()
