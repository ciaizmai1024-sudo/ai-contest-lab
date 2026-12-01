#!/usr/bin/env python3
"""Execute a notebook in a fresh kernel and assert real PNG MIME bundles are emitted."""
from __future__ import annotations
import base64, json, os, shutil, sys, tempfile
from pathlib import Path
import nbformat
from nbclient import NotebookClient


def validate(path: str, minimum: int=1) -> dict:
    source=Path(path).resolve()
    nb=nbformat.read(source,as_version=4)
    with tempfile.TemporaryDirectory(prefix='acl-image-mime-') as tmp:
        for child in source.parent.iterdir():
            dest=Path(tmp)/child.name
            if child.is_dir():shutil.copytree(child,dest)
            elif child!=source and child.suffix!='.ipynb':shutil.copy2(child,dest)
        client=NotebookClient(nb,timeout=240,kernel_name='python3',resources={'metadata':{'path':tmp}})
        client.execute()
    errors=[];png=[]
    for ci,cell in enumerate(nb.cells):
        if cell.cell_type!='code':continue
        for output in cell.get('outputs',[]):
            if output.output_type=='error':errors.append((ci,output.ename,output.evalue))
            data=output.get('data',{})
            encoded=data.get('image/png')
            if encoded:
                raw=base64.b64decode(encoded)
                if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
                    raise AssertionError(f'cell {ci}: invalid PNG bytes')
                png.append({'cell':ci,'bytes':len(raw),'has_text_fallback':'text/plain' in data})
    if errors:raise AssertionError(f'Notebook errors: {errors}')
    if len(png)<minimum:raise AssertionError(f'expected >= {minimum} image/png outputs, got {len(png)}')
    return {'path':str(source),'png_outputs':png,'error_count':len(errors)}

if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit('usage: validate_notebook_image_mime.py notebook.ipynb [minimum_png_count]')
    print(json.dumps(validate(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1),ensure_ascii=False,indent=2))
