#!/usr/bin/env python3
"""Question-level inventory for published Module 1 Notebooks; read-only, never executes cells."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
try:
    from .audit_module1_v06 import ROOT
except ImportError:  # direct script invocation
    from audit_module1_v06 import ROOT

MARKER = re.compile(r"^\s*#\s*(?:(?:补全\s*)?<(?P<bracket>\d+)>|第(?P<plain>\d+)题)\s*(?P<prompt>.*)$")
BLANK = re.compile(r"____")


def source(cell):
    value=cell.get('source','')
    return ''.join(value) if isinstance(value,list) else value


def clarity_flags(prompt: str) -> list[str]:
    flags=[]
    if not prompt.strip():flags.append('NO_PROMPT_TEXT')
    if '结果结果' in prompt:flags.append('DUPLICATED_WORD')
    if 'lambda' in prompt.lower() and not re.search(r'\d|>=|<=|大于|小于|条件|返回',prompt):
        flags.append('LAMBDA_RULE_NOT_STATED')
    if re.search(r'统计|计算|生成|筛选|取出|删除|绘制',prompt) and not re.search(r'结果|返回|输出|显示|满足|保留|存入|保存|求',prompt):
        flags.append('OUTPUT_OR_ACCEPTANCE_UNCLEAR')
    return flags


def audit_questions(manifest_path: Path, releases_root: Path) -> list[dict]:
    doc=json.loads(manifest_path.read_text(encoding='utf-8'))
    rows=[]
    for release in doc.get('releases',[]):
        if not release.get('published') or release.get('module')!='module1':continue
        for name in release.get('notebooks',[]):
            path=releases_root/release['release_id']/name
            nb=json.loads(path.read_text(encoding='utf-8'))
            for ci,cell in enumerate(nb.get('cells',[])):
                if cell.get('cell_type')!='code':continue
                lines=source(cell).splitlines()
                pending=None
                for li,line in enumerate(lines,1):
                    match=MARKER.match(line)
                    if match:
                        pending=(match.group('bracket') or match.group('plain'),match.group('prompt').strip(),li)
                    if '____' in line:
                        inline_comment=line.partition('#')[2].strip() if '#' in line else ''
                        prompt=inline_comment or (pending[1] if pending else '')
                        qnum=pending[0] if pending else None
                        rows.append({'release_id':release['release_id'],'notebook':name,
                            'cell_id':cell.get('id'),'cell_index':ci,'question_marker':qnum,
                            'source_line':li,'prompt':prompt,
                            'clarity_flags':clarity_flags(prompt),
                            'guided_file':'实训' in name})
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--json',action='store_true')
    args=ap.parse_args()
    rows=audit_questions(ROOT/'curriculum/manifest.json',ROOT/'curriculum/releases')
    if args.json:
        print(json.dumps(rows,ensure_ascii=False,indent=2));return
    flagged=[r for r in rows if r['clarity_flags']]
    bare=[r for r in rows if r['clarity_flags'] and 'NO_PROMPT_TEXT' in r['clarity_flags']]
    print('code blank sites:',len(rows))
    print('flagged sites (heuristic):',len(flagged))
    print('bare numbered prompts:',len(bare))
    for r in bare:
        print(f"{r['release_id']}/{r['notebook']} cell={r['cell_id']} q={r['question_marker']}")
    print('Heuristic flags require teacher review; no answers executed or displayed.')


if __name__=='__main__':main()
