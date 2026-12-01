import json
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

class PlotAssertOrderTests(unittest.TestCase):
    def test_current_published_module1_notebooks_assert_before_show(self):
        manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
        seen=[]
        for entry in manifest['releases']:
            if not entry.get('published') or entry.get('module')!='module1':continue
            for rel in entry.get('notebooks',[]):
                path=ROOT/'curriculum/releases'/entry['release_id']/rel
                if not path.exists() or path.suffix!='.ipynb':continue
                nb=json.loads(path.read_text(encoding='utf-8'))
                for cell in nb.get('cells',[]):
                    if cell.get('cell_type')!='code':continue
                    src=cell.get('source',[]); text=''.join(src) if isinstance(src,list) else src
                    lines=text.splitlines()
                    for index,line in enumerate(lines):
                        if 'plt.show(' not in line:continue
                        later=[i+1 for i,s in enumerate(lines[index+1:],index+1)
                               if s.lstrip().startswith('assert ')]
                        self.assertFalse(later,(entry['release_id'],rel,cell.get('id'),index+1,later))
                        seen.append((entry['release_id'],rel,cell.get('id')))
        self.assertGreater(len(seen),0)

if __name__=='__main__':unittest.main()
