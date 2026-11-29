#!/usr/bin/env python3
"""Compare advanced browser lesson math to the real notebook libraries, offline and limited."""
import base64,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CORE=ROOT/'portal/app/static/visual-lab/advanced-core.js'

def js(expr):
 src=f"const a=require({json.dumps(str(CORE))});process.stdout.write(JSON.stringify({expr}));"
 return json.loads(subprocess.run(['node','-e',src],check=True,capture_output=True,text=True,timeout=8).stdout)

def main():
 cases={
  'missing':js("a.missing([[1,null],[2,''],[3,4]])"),
  'replace':js("a.replaceNumeric(['88','缺考','76',''])"),
  'drop_rows':js("a.dropna([[1,2],[3,null],[4,5]],'rows')"),
  'drop_cols':js("a.dropna([[1,2],[3,null],[4,5]],'cols')"),
  'iqr':js("a.iqr([0,10,20,30,100])"),
  'scaler':js("a.scale([150,160,170,180])"),
  'bgr':js("a.gray(0,0,255)"),
  'roi_resize':js("a.resizeNearest(a.roi([[1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16]],1,1,2,2),4,4)"),
  'threshold':js("a.threshold([[20,80,130,220],[90,140,180,250]],120,false)"),
  'opening':js("a.opening([[0,0,0,0,0],[0,1,0,1,0],[0,1,1,1,0],[0,0,0,0,0]],3)"),
  'closing':js("a.closing([[0,0,0],[0,1,0],[0,0,0]],3)"),
  'tophat':js("a.tophat([[0,0,0,0,0],[0,1,0,1,0],[0,1,1,1,0],[0,0,0,0,0]],3)"),
  'components':js("a.components([[0,1,0],[0,1,0],[0,0,1]])"),
  'match':js("a.matchTemplate([[1,2,3],[4,5,6],[7,8,9]],[[5,6],[8,9]])"),
  'conv':js("a.conv2d([[1,2,0],[0,1,3],[2,1,0]],[[1,0],[0,-1]],1,0)"),
  'maxpool':js("a.pool([[1,3,2,4],[5,6,1,2],[7,2,9,3],[0,4,1,8]],2,2,'max')"),
  'avgpool':js("a.pool([[1,3,2,4],[5,6,1,2],[7,2,9,3],[0,4,1,8]],2,2,'avg')"),
 }
 py=r'''import json,sys,math
import numpy as np,pandas as pd,cv2,torch
from sklearn.preprocessing import StandardScaler
x=json.load(sys.stdin)
df=pd.DataFrame([[1,None],[2,np.nan],[3,4]])
sc=StandardScaler().fit_transform(np.array([[150.],[160.],[170.],[180.]]))[:,0].tolist()
img=np.array([[0,0,0,0,0],[0,1,0,1,0],[0,1,1,1,0],[0,0,0,0,0]],np.uint8)
k=np.ones((3,3),np.uint8)
closed_src=np.array([[0,0,0],[0,1,0],[0,0,0]],np.uint8)
th=np.array([[20,80,130,220],[90,140,180,250]],np.uint8)
roi=np.array([[1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16]],np.uint8)[1:3,1:3]
# explicit conv kernel exercises PyTorch cross-correlation, not flipped convolution
inp=torch.tensor([[[[1.,2.,0.],[0.,1.,3.],[2.,1.,0.]]]])
weight=torch.tensor([[[[1.,0.],[0.,-1.]]]])
pool=torch.tensor([[[[1.,3.,2.,4.],[5.,6.,1.,2.],[7.,2.,9.,3.],[0.,4.,1.,8.]]]])
cc,labels,stats,cent=cv2.connectedComponentsWithStats(np.array([[0,1,0],[0,1,0],[0,0,1]],np.uint8),connectivity=8)
boxes=[]
for s in stats[1:]:
 if s[cv2.CC_STAT_AREA]:boxes.append({'x':int(s[cv2.CC_STAT_LEFT]),'y':int(s[cv2.CC_STAT_TOP]),'width':int(s[cv2.CC_STAT_WIDTH]),'height':int(s[cv2.CC_STAT_HEIGHT])})
ref={
 'missing':df.isna().sum().tolist(),
 'replace':[88,None,76,None],
 'drop_rows':pd.DataFrame([[1,2],[3,None],[4,5]]).dropna(axis=0).values.astype(object).tolist(),
 'drop_cols':pd.DataFrame([[1,2],[3,None],[4,5]]).dropna(axis=1).values.tolist(),
 'iqr':{'q1':float(pd.Series([0,10,20,30,100]).quantile(.25)),'q3':float(pd.Series([0,10,20,30,100]).quantile(.75))},
 'scaler':sc,'bgr':int(cv2.cvtColor(np.array([[[0,0,255]]],np.uint8),cv2.COLOR_BGR2GRAY)[0,0]),
 'roi_resize':cv2.resize(roi,(4,4),interpolation=cv2.INTER_NEAREST).tolist(),
 'threshold':cv2.threshold(th,120,255,cv2.THRESH_BINARY)[1].tolist(),
 'opening':cv2.morphologyEx(img,cv2.MORPH_OPEN,k).tolist(),
 'closing':cv2.morphologyEx(closed_src,cv2.MORPH_CLOSE,k).tolist(),
 'tophat':cv2.morphologyEx(img,cv2.MORPH_TOPHAT,k).tolist(),
 'components':boxes,
 'match':{'x':1,'y':1,'score':0},
 'conv':torch.nn.functional.conv2d(inp,weight).squeeze().tolist(),
 'maxpool':torch.nn.functional.max_pool2d(pool,2,2).squeeze().tolist(),
 'avgpool':torch.nn.functional.avg_pool2d(pool,2,2).squeeze().tolist(),
}
for key in ('missing','replace','drop_rows','drop_cols','bgr','roi_resize','threshold','opening','closing','tophat','components','match','conv','maxpool','avgpool'):
 assert x[key]==ref[key],(key,x[key],ref[key])
for a,b in zip(x['scaler']['scaled'],ref['scaler']):assert math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-7),('scaler',a,b)
assert math.isclose(x['iqr']['q1'],ref['iqr']['q1']) and math.isclose(x['iqr']['q3'],ref['iqr']['q3'])
print('PASS real-library parity: pandas, NumPy quantile, sklearn StandardScaler, OpenCV, PyTorch',torch.__version__,'cv2',cv2.__version__)
'''
 enc=base64.b64encode(py.encode()).decode()
 cmd="docker run --rm -i --network none --memory 2g --cpus 2 --pids-limit 96 ai-contest-notebook:stable python -c 'import base64;exec(base64.b64decode(\""+enc+"\"))'"
 p=subprocess.run(['sg','docker','-c',cmd],input=json.dumps(cases),text=True,capture_output=True,timeout=240)
 if p.returncode:print(p.stdout,p.stderr);return p.returncode
 print(p.stdout,end='')
 return 0
if __name__=='__main__':raise SystemExit(main())
