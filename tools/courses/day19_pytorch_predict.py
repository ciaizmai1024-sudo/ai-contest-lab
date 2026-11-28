"""Day19 独立图片预测函数 predict_image。使用合成图像演示数据通路。"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa:E402
NOTE="> 校内教学复刻版 · Day19单张图像预测。演示图片为程序合成，模型是教学小模型。"
PRE="import os\nimport numpy as np\nimport torch\nimport torch.nn as nn\nfrom PIL import Image,ImageDraw\nfrom torchvision import transforms\ntorch.manual_seed(19)\n"
CLASS="""class WeatherNet(nn.Module):
    def __init__(self,nclass=3):
        super().__init__()
        self.conv=nn.Conv2d(3,8,3,padding=1)
        self.pool=nn.AdaptiveAvgPool2d((1,1))
        self.fc=nn.Linear(8,nclass)
    def forward(self,x):
        return self.fc(self.pool(torch.relu(self.conv(x))).flatten(1))
"""
PREPROCESS="""preprocess=transforms.Compose([
    transforms.Resize((64,64)),
    transforms.ToTensor(),
    transforms.Normalize(mean=(0.5,0.5,0.5),std=(0.5,0.5,0.5)),
])
"""
LESSON=[("md","# Day19 · 独立图片预测函数\n"+NOTE+"\n\n"
"任务要求掌握：Image.open → RGB → preprocess → unsqueeze(0) → device → eval/no_grad → model → max → item → class_names。"),
("code",PRE+"print('torch',torch.__version__,'PIL ready')"),
("md","## 1. 准备模型、类别名和预处理\n预测预处理必须与训练时相同；输入张量需要batch维。"),
("code",PRE+CLASS+PREPROCESS+"""
class_names=['cloudy','rainy','sunny']
device=torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model=WeatherNet(num_classes if False else 3).to(device).eval()
print('device:',device,'classes:',class_names)"""),
("md","## 2. 实现predict_image\n模型输出logits；`torch.max(logits,dim=1)`返回置信分数和类别索引。`item()`把单元素Tensor取成Python数值。"),
("code",PRE+CLASS+PREPROCESS+"""
def predict_image(image_path,model,class_names,device):
    image=Image.open(image_path).convert('RGB')
    x=preprocess(image).unsqueeze(0).to(device)
    model.eval()
    with torch.no_grad():
        logits=model(x)
        confidence,index=torch.max(logits,dim=1)
    predicted=class_names[index.item()]
    return predicted,confidence.item()
# 写一张虚构示例图并跑预测
os.makedirs('day19_examples',exist_ok=True)
im=Image.new('RGB',(48,48),(240,240,245));ImageDraw.Draw(im).ellipse((10,8,38,36),fill=(245,190,20))
im.save('day19_examples/synthetic_sunny.png')
label,confidence=predict_image('day19_examples/synthetic_sunny.png',model,class_names,device)
print('预测类别:',label,'分数:',round(confidence,3))"""),
("md","## 预测函数检查清单\n- 路径读图失败时会抛出明确文件异常。\n- RGB转换和resize/normalize与训练保持一致。\n- 单张图通过unsqueeze增加batch维。\n- 模型、输入在同一device。\n- eval和no_grad都要使用。\n- predicted.item()是类别索引，class_names[index]转成类别名。")]
# 修正教案中示例模型初始化，保持内容直接可执行。
LESSON[3]=(LESSON[3][0],LESSON[3][1].replace("WeatherNet(num_classes if False else 3)","WeatherNet(3)"))
DEMO=[("md","教师演示：将图片改成灰度或不同尺寸会被统一转RGB并Resize；不应对每个文件重复训练。"),
("code",PRE+CLASS+PREPROCESS+"""
class_names=['cloudy','rainy','sunny'];device=torch.device('cpu')
model=WeatherNet(3).to(device).eval()
# 验证模型接受(N,C,H,W)，输出(N,类别数)
img=Image.new('RGB',(90,40),(100,130,160));img.save('day19_demo.png')
x=preprocess(Image.open('day19_demo.png').convert('RGB')).unsqueeze(0).to(device)
with torch.no_grad(): scores=model(x)
print('input:',tuple(x.shape),'output:',tuple(scores.shape))""")]
FILL_FN=[("md","# 03 函数名填空\n"+NOTE+"\n\n补齐图像读入、维度和推理上下文中的函数名。"),
("code",PRE+CLASS+PREPROCESS+"""
os.makedirs('day19_examples',exist_ok=True)
Image.new('RGB',(48,48),(240,200,30)).save('day19_examples/synthetic_sunny.png')
path='day19_examples/synthetic_sunny.png'
# <1> 打开图片
image=Image.⦇open⦈(path).convert('RGB')
# <2> 预处理后增加batch维
x=preprocess(image).⦇unsqueeze⦈(0)
# <3> 在推理时关闭梯度
with torch.⦇no_grad⦈():
    logits=WeatherNet(3)(x)
print(x.shape,logits.shape)"""),
("code","""scores=torch.tensor([[0.1,0.8,0.1]])
# <4> 求每行最大类别得分和索引
confidence,index=torch.⦇max⦈(scores,dim=1)
# <5> Tensor标量转Python数值
print(index.⦇item⦈(),confidence.item())"""),]
FILL_ARG=[("md","# 04 参数填空\n"+NOTE+"\n\n填入颜色、batch维、尺寸、设备与类别名索引。"),
("code",PRE+CLASS+PREPROCESS+"""
image=Image.new('RGB',(20,30))
# <1> PIL图片转RGB
image=image.convert(⦃'RGB'⦄)
x=preprocess(image)
# <2> 新增第0维作为batch
x=x.unsqueeze(⦃0⦄)
print(x.shape)"""),
("code","""device=torch.device('cpu')
# <3> 把数据放到device
x=x.to(⦃device⦄)
# <4> 预测索引转Python int并取类别名
class_names=['cloudy','rainy','sunny']
index=torch.tensor(2)
print(class_names[⦃index.item()⦄])"""),]
FILL_CODE=[("md","# 05 完整代码补全\n"+NOTE+"\n\n补全predict_image核心代码。"),
("code",PRE+CLASS+PREPROCESS+"""
class_names=['cloudy','rainy','sunny'];device=torch.device('cpu');model=WeatherNet(3).eval()
def predict_image(image_path,model,class_names,device):
    # <1> 读取图片并转RGB
    ⟦image=Image.open(image_path).convert('RGB')⟧
    # <2> 预处理、增加batch维、迁移设备
    ⟦x=preprocess(image).unsqueeze(0).to(device)⟧
    model.eval()
    with torch.no_grad():
        # <3> 前向得到logits
        ⟦logits=model(x)⟧
        confidence,index=torch.max(logits,dim=1)
    return class_names[index.item()],confidence.item()
os.makedirs('day19_examples',exist_ok=True)
Image.new('RGB',(40,40),(100,120,150)).save('day19_examples/input.png')
print(predict_image('day19_examples/input.png',model,class_names,device))"""),]
BUGS=[("md","# 06 错误修复\n"+NOTE+"\n\n每段修复后都需有正确shape/类别结果。"),
("md","### 错误1：没有把单张图片增加batch维"),("code","""import torch
x=torch.zeros(3,64,64)
conv=torch.nn.Conv2d(3,8,3,padding=1)
y=conv(x)
assert y.shape[0]==1
print('修复1')"""),
("md","### 错误2：选择了不存在的CUDA设备编号"),("code","""import torch
x=torch.ones(1,3).to(torch.device('cuda:99'))
assert x.device.index == 99
print('修复2')"""),
("md","### 错误3：多元素Tensor不能直接作为Python列表下标"),("code","""import torch
names=['a','b','c'];idx=torch.tensor([1,2])
label=names[idx]
assert label=='b'
print('修复3')"""),
("md","### 错误4：忘记convert RGB，预处理缺少3通道"),("code","""import torch
from PIL import Image
from torchvision import transforms
im=Image.new('L',(20,20))
x=transforms.ToTensor()(im)
assert x.shape[0]==3
print('修复4')"""),
("md","### 错误5：用argmax后忘记指定类别维"),("code","""import torch
logits=torch.tensor([[0.1,0.9],[0.8,0.2]])
pred=logits.argmax()
assert pred.shape==(2,)
print('修复5')""")]
FIXED=[("md",""),("code","""import torch
x=torch.zeros(3,64,64).unsqueeze(0)
conv=torch.nn.Conv2d(3,8,3,padding=1)
y=conv(x)
assert y.shape==(1,8,64,64)
print('修复1')"""),
("md",""),("code","""import torch
x=torch.ones(1,3).to(torch.device('cpu'))
assert x.device.type == 'cpu'
print('修复2')"""),
("md",""),("code","""import torch
names=['a','b','c'];idx=torch.tensor([2])
label=names[idx.item()]
assert label=='c'
print('修复3')"""),
("md",""),("code","""import torch
from PIL import Image
from torchvision import transforms
im=Image.new('L',(20,20)).convert('RGB')
x=transforms.ToTensor()(im)
assert x.shape[0]==3
print('修复4')"""),
("md",""),("code","""import torch
logits=torch.tensor([[0.1,0.9],[0.8,0.2]])
pred=logits.argmax(dim=1)
assert pred.shape==(2,)
print('修复5')""")]
PRACTICE=[("md","# 07 独立实训 · 写出完整单图预测函数\n"+NOTE+"\n\n根据给定中文要求补完整predict_image，并对两张合成图片运行。"),
("code",PRE+CLASS+PREPROCESS+"""
class_names=['cloudy','rainy','sunny'];device=torch.device('cpu');model=WeatherNet(3).to(device)
def predict_image(image_path,model,class_names,device):
    # <1> 读图并转RGB
    image=⟦Image.open(image_path).convert('RGB')⟧
    # <2> preprocess -> 增加batch -> device
    x=⟦preprocess(image).unsqueeze(0).to(device)⟧
    model.eval()
    with torch.no_grad():
        # <3> 模型前向
        logits=⟦model(x)⟧
        confidence,index=⟦torch.max(logits,dim=1)⟧
    return class_names[index.item()],confidence.item()"""),
("code","""os.makedirs('day19_examples',exist_ok=True)
Image.new('RGB',(42,30),(250,180,20)).save('day19_examples/a.png')
Image.new('RGB',(30,48),(100,130,160)).save('day19_examples/b.png')
# <4> 调用预测函数，预测名必须属于类别列表
label,score=predict_image('day19_examples/a.png',model,class_names,device)
⟦assert label in class_names and np.isfinite(score)⟧
print('预测:',label,'置信分数:',round(score,3))""")]
TEST=[("md","# 08 限时测试 · Day19（30分钟）\n"+NOTE+"\n\n完成单图预测函数及batch shape断言。"),
("code",PRE+CLASS+PREPROCESS+"""
model=WeatherNet(3).eval(); device=torch.device('cpu'); names=['c','r','s']
def predict_image(path):
    # <1> 读图、RGB、预处理、batch维和device
    x=⟦preprocess(Image.open(path).convert('RGB')).unsqueeze(0).to(device)⟧
    with torch.no_grad():
        # <2> 前向预测
        logits=⟦model(x)⟧
        # <3> 最大类别分数与索引
        conf,idx=⟦torch.max(logits,dim=1)⟧
    return names[idx.item()],conf.item()"""),
("code","""os.makedirs('day19_test',exist_ok=True)
Image.new('RGB',(20,32),(20,100,220)).save('day19_test/x.png')
label,score=predict_image('day19_test/x.png')
# <4> 验证返回类别和置信度
⟦assert label in names and np.isfinite(score)⟧
print(label,round(score,3))""")]
DAY={"id":"day19-pytorch-predict","module":"module2","day":19,"title":"独立编写PyTorch单图像预测函数","difficulty":"进阶","minutes":210,"dest":"模块二专项训练/Day19_单图预测",
"lesson":LESSON,"demo_extra":DEMO,"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day19 · 单图像预测\n\n实现predict_image：PIL读取/转RGB、与训练一致的preprocess、unsqueeze batch、device迁移、eval/no_grad、logits最大值、item与类别名。输入图片是合成数据；未宣称模型具备真实天气识别能力。\n"}
if __name__=='__main__':
 rel,tea,spec=build_day(DAY);print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
