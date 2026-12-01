"""Smoke-test generated student code from all plotting course generators (run in course image)."""
import importlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.courses.nbkit import student_cells
MODULES=['day06_matplotlib','day07_seaborn','day08_sklearn','day09_module1_mock','day10_opencv_basics','day11_opencv_binary_morphology','day12_opencv_contours_template','day13_opencv_card_digits','day15_pytorch_dataset']
for name in MODULES:
    module=importlib.import_module('tools.courses.'+name);day=module.DAY
    cells=list(day['lesson'])
    for group in day.get('exercises',{}).values():cells.extend(group)
    if 'bugfix' in day:cells.extend(day['bugfix'][0])
    generated=student_cells(cells)
    source='\n'.join(text for kind,text in generated if kind=='code')
    assert "matplotlib.use('Agg')" not in source and 'matplotlib.use("Agg")' not in source,name
    if 'matplotlib' in source:
        assert 'AI_CONTEST_HEADLESS_TEST' in source and 'inline' in source,name
    print(name,'generated student notebook is interactive-inline/headless-test switchable')
