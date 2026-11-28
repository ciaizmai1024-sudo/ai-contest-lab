"""Day15 PyTorch图像数据集、transforms、ImageFolder与DataLoader。使用合成小图。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内教学复刻版 · Day15图像数据集。图片为程序绘制的合成天气图标，不代表真实天气图像。"
PRE = ("import os\nimport random\nimport numpy as np\nimport torch\nfrom PIL import Image, ImageDraw\nfrom torchvision import datasets, transforms\nfrom torch.utils.data import DataLoader, random_split\n")
GEN = """def make_weather_data(root=None, per_class=8):
    root = root or f'day15_weather_{per_class}'
    classes = ['sunny', 'cloudy', 'rainy']
    os.makedirs(root, exist_ok=True)
    for label, name in enumerate(classes):
        folder = os.path.join(root, name)
        os.makedirs(folder, exist_ok=True)
        for i in range(per_class):
            im = Image.new('RGB', (48, 48), (235, 240, 250))
            d = ImageDraw.Draw(im)
            if name == 'sunny':
                d.ellipse((14+i%3, 12, 34+i%3, 32), fill=(245, 180+i, 20))
                d.rectangle((0, 38, 47, 47), fill=(70, 170, 70))
            elif name == 'cloudy':
                d.ellipse((7, 17, 27, 37), fill=(130+i, 140, 155))
                d.ellipse((19, 11, 39, 37), fill=(145, 150+i, 165))
            else:
                d.ellipse((8, 10, 39, 31), fill=(100, 120, 150))
                for x in (14, 24, 34):
                    d.line((x, 32, x-4, 43), fill=(30, 100, 230), width=2)
            im.save(os.path.join(folder, f'{name}_{i:02d}.png'))
    return root
"""

LESSON = [
("md", "# Day15 · 图像数据集与DataLoader\n"+NOTE+"\n\n"
 "**目标**：PIL读RGB、定义transforms、ImageFolder自动标注、查看class_to_idx/classes、划分训练验证集、批量读取。\n\n"
 "采用小型合成数据演示完整接口。真实天气模型需合法真实数据，不能用合成图指标冒充真实泛化能力。"),
("code", PRE+"print('torch',torch.__version__)\nprint('CUDA:',torch.cuda.is_available())"),
("md", "## 1. ImageFolder目录规则\n目录必须是`root/类别名/图片文件`；ImageFolder按类别子目录名排序并生成数字标签。"),
("code", PRE+GEN+"""
root = make_weather_data()
raw = datasets.ImageFolder(root)
print('类别:', raw.classes)
print('类别映射:', raw.class_to_idx)
print('样本数:', len(raw))
image, label = raw[0]
print('PIL类型:', type(image).__name__, '标签编号:', label, '类别名:', raw.classes[label])"""),
("md", "## 2. transforms：Resize、ToTensor、Normalize\nPIL转Tensor后shape为`(C,H,W)`、数值一般在0~1；Normalize逐通道按`(x-mean)/std`处理。"),
("code", """transform = transforms.Compose([
    transforms.Resize((32, 32)),
    transforms.ToTensor(),
    transforms.Normalize(mean=(0.5,0.5,0.5), std=(0.5,0.5,0.5)),
])
data = datasets.ImageFolder(root, transform=transform)
x, y = data[0]
print('单图Tensor:', tuple(x.shape), x.dtype, 'label:', y)
print('归一化范围:', round(float(x.min()),2), round(float(x.max()),2))"""),
("md", "## 3. random_split：训练集与验证集\n80%用于训练、20%用于验证。固定generator种子可复现划分。小样本集使用`num_workers=0`，避免Notebook多进程问题。"),
("code", """n_train = int(0.8 * len(data))
n_val = len(data) - n_train
train_set, val_set = random_split(data, [n_train, n_val],
                                  generator=torch.Generator().manual_seed(7))
print('train:', len(train_set), 'validation:', len(val_set))"""),
("md", "## 4. DataLoader与batch维\n`batch_size`控制每次取多少张；训练集通常shuffle=True，验证集False。"),
("code", """train_loader = DataLoader(train_set, batch_size=4, shuffle=True, num_workers=0)
val_loader = DataLoader(val_set, batch_size=4, shuffle=False, num_workers=0)
images, labels = next(iter(train_loader))
print('一个batch:', tuple(images.shape), '标签:', tuple(labels.shape))
print('类别编号:', labels.tolist())"""),
("md", "## 5. 用Matplotlib看一个batch\n为显示先反归一化：`x*0.5+0.5`，再把CHW变成HWC。"),
("code", """images, labels = next(iter(val_loader))
fig, axes = plt.subplots(1, len(labels), figsize=(9,2))
for i, ax in enumerate(axes):
    shown = (images[i] * 0.5 + 0.5).permute(1,2,0).numpy()
    ax.imshow(shown); ax.set_title(raw.classes[int(labels[i])]); ax.axis('off')
plt.show()"""),
]
# Need pyplot in lesson cells (locally import, no network/UI).
LESSON[1] = ("code", "import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"+PRE+"print('torch',torch.__version__)\nprint('CUDA:',torch.cuda.is_available())")
LESSON[2] = (LESSON[2][0], LESSON[2][1])
LESSON[3] = ("code", "import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"+PRE+GEN+LESSON[3][1].split("\n",1)[1])
LESSON[11] = ("code", "import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"+PRE+LESSON[11][1])

DEMO=[("md","教师演示：对照raw[0]的PIL对象和transform后Tensor；观察batch多出的第0维。"),
("code", "import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"+PRE+GEN+"""
root=make_weather_data()
transform=transforms.Compose([transforms.Resize((32,32)),transforms.ToTensor()])
ds=datasets.ImageFolder(root,transform=transform)
print('class_to_idx:',ds.class_to_idx,'len:',len(ds))
loader=DataLoader(ds,batch_size=6,shuffle=False,num_workers=0)
x,y=next(iter(loader))
print('batch:',tuple(x.shape),'labels:',y.tolist())""")]

FILL_FN=[("md","# 03 函数名填空\n"+NOTE+"\n\n补充PyTorch数据管线中的函数/类名。"),
("code", PRE+GEN+"""
root=make_weather_data()
# <1> 从按类别目录组织的数据创建ImageFolder
ds=datasets.⦇ImageFolder⦈(root)
print(ds.classes, len(ds))"""),
("code","""# <2> 组合多步预处理
transform=transforms.⦇Compose⦈([transforms.Resize((32,32)),transforms.ToTensor()])
ds=datasets.ImageFolder(root,transform=transform)
# <3> 创建批量加载器
loader=⦇DataLoader⦈(ds,batch_size=4,shuffle=False,num_workers=0)
x,y=next(iter(loader))
print(tuple(x.shape),tuple(y.shape))"""),]
FILL_ARG=[("md","# 04 参数填空\n"+NOTE+"\n\n填入resize尺寸、归一化参数与划分比例。"),
("code",PRE+GEN+"""
root=make_weather_data()
transform=transforms.Compose([
 transforms.Resize(⦃(32,32)⦄),
 transforms.ToTensor(),
 transforms.Normalize(mean=⦃(0.5,0.5,0.5)⦄,std=(0.5,0.5,0.5))])
ds=datasets.ImageFolder(root,transform=transform)
print(tuple(ds[0][0].shape))"""),
("code","""# <3> batch_size为4；读取worker数为0
loader=DataLoader(ds,batch_size=⦃4⦄,shuffle=True,
                  num_workers=⦃0⦄)
x,y=next(iter(loader))
# <4> 训练集占80%
n_train=int(⦃0.8⦄*len(ds)); n_val=len(ds)-n_train
train_set,val_set=random_split(ds,[n_train,n_val],generator=torch.Generator().manual_seed(7))
print(len(train_set),len(val_set),tuple(x.shape))"""),]
FILL_CODE=[("md","# 05 完整代码补全\n"+NOTE+"\n\n补全数据读入与batch生成。"),
("code",PRE+GEN+"""
root=make_weather_data()
transform=transforms.Compose([transforms.Resize((32,32)),transforms.ToTensor()])
# <1> 构造带transform的数据集
⟦ds=datasets.ImageFolder(root,transform=transform)⟧
# <2> 划分80%训练与20%验证
n_train=int(0.8*len(ds)); n_val=len(ds)-n_train
⟦train_set,val_set=random_split(ds,[n_train,n_val],generator=torch.Generator().manual_seed(7))⟧
print('train/val:',len(train_set),len(val_set))"""),
("code","""# <3> 建立batch_size=4、shuffle开启的训练DataLoader
⟦train_loader=DataLoader(train_set,batch_size=4,shuffle=True,num_workers=0)⟧
images,labels=next(iter(train_loader))
# <4> 检查batch维度和标签维度
⟦assert images.shape[0]==labels.shape[0]==4⟧
print(tuple(images.shape),tuple(labels.shape))"""),]
BUGS=[("md","# 06 错误修复\n"+NOTE+"\n\n修复后所有assert通过。"),
("md","### 错误1：ImageFolder路径根目录不存在"),("code","""import os
from torchvision import datasets
try:
 ds=datasets.ImageFolder('missing_weather_folder')
except FileNotFoundError:
 ds=None
assert ds is not None
print('修复1')"""),
("md","### 错误2：Normalize的mean/std通道数与RGB不一致"),("code","""import torch
from PIL import Image
from torchvision import transforms
im=Image.new('RGB',(8,8))
x=transforms.Normalize(mean=(0.5,0.5),std=(0.5,0.5))(transforms.ToTensor()(im))
assert x.shape[0]==3
print('修复2')"""),
("md","### 错误3：DataLoader批次标签和图片数量不一致"),("code","""import torch
from torch.utils.data import TensorDataset,DataLoader
x=torch.zeros(5,3);y=torch.zeros(4,dtype=torch.long)
ds=TensorDataset(x,y)
loader=DataLoader(ds,batch_size=2)
assert len(ds)==5
print('修复3')"""),
("md","### 错误4：random_split长度之和不等于数据集长度"),("code","""import torch
from torch.utils.data import TensorDataset,random_split
x=torch.arange(10);ds=TensorDataset(x)
a,b=random_split(ds,[7,4])
assert len(a)+len(b)==len(ds)
print('修复4')"""),
("md","### 错误5：把CHW错误当成HWC显示维度"),("code","""import torch
x=torch.zeros(3,12,20)
h,w,c=x.shape
assert c==3
print('修复5')""")]
FIXED=[("md",""),("code","""import os
from PIL import Image
from torchvision import datasets
root='day15_bugfix_data'
os.makedirs(os.path.join(root,'sunny'),exist_ok=True)
Image.new('RGB',(8,8)).save(os.path.join(root,'sunny','x.png'))
ds=datasets.ImageFolder(root)
assert len(ds)==1
print('修复1')"""),
("md",""),("code","""import torch
from PIL import Image
from torchvision import transforms
im=Image.new('RGB',(8,8))
x=transforms.Normalize(mean=(0.5,0.5,0.5),std=(0.5,0.5,0.5))(transforms.ToTensor()(im))
assert x.shape[0]==3
print('修复2')"""),
("md",""),("code","""import torch
from torch.utils.data import TensorDataset,DataLoader
x=torch.zeros(5,3);y=torch.zeros(5,dtype=torch.long)
ds=TensorDataset(x,y);batch=next(iter(DataLoader(ds,batch_size=2)))
assert batch[0].shape[0]==batch[1].shape[0]==2
print('修复3')"""),
("md",""),("code","""import torch
from torch.utils.data import TensorDataset,random_split
x=torch.arange(10);ds=TensorDataset(x)
a,b=random_split(ds,[8,2],generator=torch.Generator().manual_seed(1))
assert len(a)+len(b)==len(ds)
print('修复4')"""),
("md",""),("code","""import torch
x=torch.zeros(3,12,20)
c,h,w=x.shape
assert c==3 and (h,w)==(12,20)
print('修复5')""")]
PRACTICE=[("md","# 07 独立实训 · 合成天气数据管线\n"+NOTE+"\n\n运行生成的合成图片数据，构建ImageFolder与DataLoader。"),
("code",PRE+GEN+"""
root=make_weather_data(per_class=10)
transform=transforms.Compose([transforms.Resize((32,32)),transforms.ToTensor()])
# <1> 创建数据集
⟦ds=datasets.ImageFolder(root,transform=transform)⟧
assert len(ds)==30 and len(ds.classes)==3
# <2> 划分训练集与验证集
n_train=int(0.8*len(ds)); n_val=len(ds)-n_train
train_set,val_set=⟦random_split(ds,[n_train,n_val],generator=torch.Generator().manual_seed(10))⟧
print(len(train_set),len(val_set),ds.class_to_idx)"""),
("code","""# <3> 训练loader每batch取6张、启用打乱
loader=⟦DataLoader(train_set,batch_size=6,shuffle=True,num_workers=0)⟧
images,labels=next(iter(loader))
# <4> 检查输入形状(B,C,H,W)
⟦assert tuple(images.shape)==(6,3,32,32)⟧
print('标签shape:',tuple(labels.shape))""")]
TEST=[("md","# 08 限时测试 · Day15（25分钟）\n"+NOTE+"\n\n完成图像预处理与DataLoader构建。"),
("code",PRE+GEN+"""
root=make_weather_data(per_class=5)
transform=transforms.Compose([transforms.Resize((24,24)),transforms.ToTensor()])
# <1> 创建图像数据集
⟦ds=datasets.ImageFolder(root,transform=transform)⟧
assert len(ds)==15
# <2> 获取单个样本并断言C,H,W
image,label=ds[0]
⟦assert tuple(image.shape)==(3,24,24)⟧"""),
("code","""# <3> 创建不打乱、batch_size=5的数据加载器
⟦loader=DataLoader(ds,batch_size=5,shuffle=False,num_workers=0)⟧
x,y=next(iter(loader))
assert x.shape[0]==y.shape[0]==5
print('class_to_idx:',ds.class_to_idx,'batch:',tuple(x.shape))""")]
DAY={"id":"day15-pytorch-dataset","module":"module2","day":15,"title":"PyTorch图像数据集、transforms、ImageFolder与DataLoader","difficulty":"基础","minutes":190,
"dest":"模块二专项训练/Day15_图像数据集","lesson":LESSON,"demo_extra":DEMO,
"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},
"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day15 · 图像数据集\n\n使用程序绘制的小型合成图像，练习PIL RGB、Resize/ToTensor/Normalize、ImageFolder类别映射、random_split(80/20)、DataLoader及(B,C,H,W) batch形状。合成图仅用于教学接口验证，不代表真实天气识别能力。\n"}
if __name__=='__main__':
 rel,tea,spec=build_day(DAY);print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
