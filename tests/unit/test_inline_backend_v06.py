import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'staging/v06/official-sample-alignment'

class InlineBackendOverlayTests(unittest.TestCase):
    def test_all_backend_overlays_are_unpublished_and_remove_hardcoded_agg(self):
        manifest=json.loads((STAGE/'curriculum/manifest.json').read_text(encoding='utf-8'))
        overlays=[e for e in manifest['releases'] if e['release_id'].endswith('-v2-inline')]
        self.assertEqual(len(overlays),11)
        for entry in overlays:
            self.assertFalse(entry['published'],entry['release_id'])
            folder=STAGE/'curriculum/releases'/entry['release_id']
            for p in folder.rglob('*.ipynb'):
                nb=json.loads(p.read_text(encoding='utf-8'))
                for c in nb.get('cells',[]):
                    if c.get('cell_type')!='code':continue
                    src=''.join(c.get('source',[])) if isinstance(c.get('source'),list) else c.get('source','')
                    self.assertNotIn("matplotlib.use('Agg')",src,(entry['release_id'],p.name,c.get('id')))
                    self.assertNotIn('matplotlib.use("Agg")',src,(entry['release_id'],p.name,c.get('id')))
                    if 'get_ipython' in src:
                        self.assertIn('AI_CONTEST_HEADLESS_TEST',src)

    def test_old_releases_remain_and_v2_destinations_are_additive(self):
        root=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
        entries={e['release_id']:e for e in root['releases']}
        self.assertFalse(entries['day06-matplotlib']['published'])
        self.assertFalse(entries['day06-matplotlib-v2-inline']['published'])
        self.assertTrue(entries['day06-matplotlib-v3-inline']['published'])
        self.assertNotEqual(entries['day06-matplotlib']['destination'],entries['day06-matplotlib-v2-inline']['destination'])
        self.assertTrue(entries['day19-pytorch-predict-v2']['published'])
        self.assertEqual(entries['day19-pytorch-predict-v2']['quality_gates'][0]['result'],'UNVERIFIED')

if __name__=='__main__':unittest.main()
