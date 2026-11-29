#!/usr/bin/env python3
"""Compare browser math helpers with real NumPy in the existing notebook image.

Requires Docker and the already-built ai-contest-notebook:stable image. Runs network-off with
resource limits and does not touch Compose services, student volumes, or the GPU.
"""
from __future__ import annotations
import base64
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "portal/app/static/visual-lab/numpy-core.js"


def js(expr):
    source = f"const n=require({json.dumps(str(CORE))});process.stdout.write(JSON.stringify({expr}));"
    out = subprocess.run(["node", "-e", source], check=True, capture_output=True, text=True, timeout=5)
    return json.loads(out.stdout)


def main():
    if not shutil.which("docker"):
        raise SystemExit("BLOCKED: docker command missing")
    cases = {
        "shape": js("n.shape(3,4).shape"),
        "slice": js("n.sliceIndices(8,1,7,2).map(i=>[10,20,30,40,50,60,70,80][i])"),
        "axis0": js("n.axis([[1,2,3],[4,5,6]],0,'sum')"),
        "axis1": js("n.axis([[1,2,3],[4,5,6]],1,'mean')"),
        "reshape": js("n.reshape([1,2,3,4,5,6],2,3)"),
        "nan": js("n.missing([12,NaN,18,20])"),
        "filter": js("n.booleanFilter([58,72,90,65,88],60).selected"),
        "argsort": js("n.argsort([76,92,68,85],false)"),
    }
    code = r'''import json, math, sys
import numpy as np
actual=json.load(sys.stdin)
a=np.array([[1,2,3],[4,5,6]])
np_ref={
 "shape":[3,4],
 "slice":np.array([10,20,30,40,50,60,70,80])[1:7:2].tolist(),
 "axis0":a.sum(axis=0).tolist(),
 "axis1":a.mean(axis=1).tolist(),
 "reshape":np.arange(1,7).reshape(2,3).tolist(),
 "nan":{"count":int(np.isnan([12,np.nan,18,20]).sum()),"sum":None,
       "nansum":float(np.nansum([12,np.nan,18,20])),"mean":None,
       "nanmean":float(np.nanmean([12,np.nan,18,20]))},
 "filter":np.array([58,72,90,65,88])[np.array([58,72,90,65,88])>=60].tolist(),
 "argsort":{"indices":np.argsort([76,92,68,85]).tolist(),"sorted":np.sort([76,92,68,85]).tolist()}}
assert actual["shape"] == np_ref["shape"]
for key in ("slice","axis0","axis1","reshape","filter","argsort"):
 assert actual[key] == np_ref[key], (key,actual[key],np_ref[key])
assert actual["nan"]["count"] == np_ref["nan"]["count"]
assert actual["nan"]["sum"] is None and actual["nan"]["mean"] is None
assert actual["nan"]["nansum"] == np_ref["nan"]["nansum"]
assert math.isclose(actual["nan"]["nanmean"],np_ref["nan"]["nanmean"],rel_tol=1e-12)
print("PASS NumPy parity:", ", ".join(actual.keys()), "using NumPy",np.__version__)
'''
    encoded = base64.b64encode(code.encode()).decode()
    command = ("docker run --rm -i --network none --memory 1g --cpus 1 --pids-limit 64 "
               "ai-contest-notebook:stable python -c 'import base64;exec(base64.b64decode(\"" + encoded + "\"))'")
    proc = subprocess.run(["sg", "docker", "-c", command], input=json.dumps(cases),
                          text=True, capture_output=True, timeout=180)
    if proc.returncode:
        print(proc.stdout, end="")
        print(proc.stderr, end="")
        raise SystemExit(proc.returncode)
    print(proc.stdout, end="")


if __name__ == "__main__":
    main()
