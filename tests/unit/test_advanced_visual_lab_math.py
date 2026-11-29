import json
import math
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
CORE=ROOT/'portal/app/static/visual-lab/advanced-core.js'
NODE=shutil.which('node')

@unittest.skipUnless(NODE,'Node.js required')
class AdvancedVisualMathTests(unittest.TestCase):
    def js(self,expr):
        script=f"const a=require({json.dumps(str(CORE))});process.stdout.write(JSON.stringify({expr}));"
        p=subprocess.run([NODE,'-e',script],check=True,capture_output=True,text=True,timeout=5)
        return json.loads(p.stdout)

    def test_dataframe_head_and_shape(self):
        self.assertEqual(self.js("({d:a.dataframe([[1,2],[3,4]],['x','y']),h:a.head([[1],[2],[3]],2)})"),
                         {'d':{'columns':['x','y'],'rows':[[1,2],[3,4]]},'h':[[1],[2]]})

    def test_loc_label_and_iloc_position(self):
        self.assertEqual(self.js("({l:a.loc([[88],[76],[92]],['林','周','吴'],['周']),i:a.iloc([[88],[76],[92]],[2,0])})"),
                         {'l':[[76]],'i':[[92],[88]]})

    def test_missing_replace_and_dropna(self):
        self.assertEqual(self.js("a.missing([[1,null],[2,''],[3,4]])"),[0,2])
        self.assertEqual(self.js("a.replaceNumeric(['88','缺考','76',''])"),[88,None,76,None])
        self.assertEqual(self.js("a.dropna([[1,2],[3,null],[4,5]],'rows')"),[[1,2],[4,5]])
        self.assertEqual(self.js("a.dropna([[1,2],[3,null],[4,5]],'cols')"),[[1],[3],[4]])

    def test_iqr_and_box_summary(self):
        self.assertEqual(self.js("a.iqr([0,10,20,30,100])"),
                         {'sorted':[0,10,20,30,100],'q1':10,'q3':30,'iqr':20,'lower':-20,'upper':60,'outliers':[100]})
        self.assertEqual(self.js("a.box([0,10,20,30,100])"),
                         {'min':0,'q1':10,'median':20,'q3':30,'max':30,'outliers':[100]})

    def test_apply_map_and_onehot(self):
        self.assertEqual(self.js("a.applyRows([[1,2],[4,5]],'sum')"),[3,9])
        self.assertEqual(self.js("a.mapLabels(['No','Yes','bad'],{No:0,Yes:1})"),[0,1,None])
        self.assertEqual(self.js("a.oneHot(['sunny','cloudy','sunny'])"),
                         {'categories':['cloudy','sunny'],'encoded':[[0,1],[1,0],[0,1]]})

    def test_histogram_and_crosstab(self):
        self.assertEqual(self.js("a.histogram([0,1,2,3],2)"),{'edges':[0,1.5,3],'counts':[2,2]})
        self.assertEqual(self.js("a.crosstab([['a','x'],['a','y'],['b','y']],true)"),
                         {'rows':['a','b'],'columns':['x','y'],'values':[[0.5,0.5],[0,1]]})

    def test_standard_scaler_population_std(self):
        o=self.js("a.scale([1,2,3])")
        self.assertEqual(o['mean'],2)
        self.assertTrue(math.isclose(o['std'],math.sqrt(2/3),rel_tol=1e-12))
        self.assertTrue(all(math.isclose(x,y,abs_tol=1e-12) for x,y in zip(o['scaled'],[-1.224744871391589,0,1.224744871391589])))

    def test_split_reproducible_and_stratified(self):
        x=self.js("a.split(['a','b','c','d','e','f','g','h'],.75,42,[0,1,0,1,0,0,1,1],true)")
        self.assertEqual(len(x['train']),6);self.assertEqual(len(x['test']),2)
        self.assertEqual(x['train_labels'].count(1),3);self.assertEqual(x['test_labels'].count(1),1)
        self.assertEqual(x,self.js("a.split(['a','b','c','d','e','f','g','h'],.75,42,[0,1,0,1,0,0,1,1],true)"))

    def test_forest_importance_is_explicitly_demo_and_normalized(self):
        o=self.js("a.forestVote(['a','b','c'])")
        self.assertEqual(o['label'],'原理示意；不是随机森林训练结果')
        self.assertTrue(math.isclose(sum(o['feature_importance']),1,rel_tol=1e-12))

    def test_pixel_grayscale_roi_resize_threshold(self):
        self.assertEqual(self.js("a.bgrPixel(10,20,30)"),{'B':10,'G':20,'R':30,'RGB':[30,20,10]})
        self.assertEqual(self.js("a.gray(0,0,255)"),76)
        self.assertEqual(self.js("a.roi([[1,2,3],[4,5,6],[7,8,9]],1,1,2,2)"),[[5,6],[8,9]])
        self.assertEqual(self.js("a.resizeNearest([[1,2],[3,4]],4,4)"),[[1,1,2,2],[1,1,2,2],[3,3,4,4],[3,3,4,4]])
        self.assertEqual(self.js("a.threshold([[10,100],[150,250]],100,false)"),[[0,0],[255,255]])

    def test_morphology_open_close_tophat(self):
        img=[[0,0,0,0,0],[0,1,0,1,0],[0,1,1,1,0],[0,0,0,0,0]]
        self.assertEqual(self.js(f"a.opening({json.dumps(img)},3)"),[[0]*5 for _ in range(4)])
        x=[[0,0,0],[0,1,0],[0,0,0]]
        self.assertEqual(self.js(f"a.closing({json.dumps(x)},3)"),[[1,1,1],[1,1,1],[1,1,1]])
        self.assertTrue(self.js(f"a.tophat({json.dumps(img)},3)"))

    def test_sobel_components_and_template_match(self):
        self.assertEqual(self.js("a.components([[0,1,0],[0,1,0],[0,0,1]])"),[{'x':1,'y':0,'width':2,'height':3}])
        self.assertEqual(self.js("a.matchTemplate([[1,2,3],[4,5,6],[7,8,9]],[[5,6],[8,9]])"),{'x':1,'y':1,'score':0})
        self.assertEqual(len(self.js("a.sobel([[0,0,0],[0,255,255],[0,255,255]])")),3)

    def test_tensor_imagefolder_conv_pool_and_shapes(self):
        self.assertEqual(self.js("a.tensorShape([2,3,4,5])"),{'shape':[2,3,4,5],'nDim':4,'elements':120,'layout':'NCHW'})
        self.assertEqual(self.js("a.imageFolder(['sunny','cloudy','sunny']).class_to_idx"),{'cloudy':0,'sunny':1})
        self.assertEqual(self.js("a.conv2d([[1,2,0],[0,1,3],[2,1,0]],[[1,0],[0,-1]],1,0)"),[[0,-1],[-1,1]])
        self.assertEqual(self.js("a.pool([[1,3,2,4],[5,6,1,2],[7,2,9,3],[0,4,1,8]],2,2,'max')"),[[6,4],[7,9]])
        self.assertEqual(self.js("a.boxShape(200,5,1,2)"),200)
        self.assertEqual(self.js("a.linearFeatures(24,50,50)"),60000)

    def test_one_gradient_step_updates_weights_and_save_load_roundtrip(self):
        o=self.js("a.trainStep([1,2],[2,4],0,0,.1)")
        updated_loss=(((o['new_w']*1+o['new_b']-2)**2)+((o['new_w']*2+o['new_b']-4)**2))/2
        self.assertLess(updated_loss,o['loss'])
        self.assertNotEqual(o['new_w'],0)
        self.assertEqual(self.js("a.saveLoad({weight:[[.75]],bias:[.2]})"),{'weight':[[.75]],'bias':[.2]})

    def test_prediction_explicitly_marked_simulated(self):
        self.assertEqual(self.js("a.simulatedPredict([.1,.8,.1])"),{'scores':[.1,.8,.1],'index':1,'label':'演示类别','warning':'模拟得分，不是真实模型预测'})

if __name__=='__main__':unittest.main()
