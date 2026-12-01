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
"官方接口：predict_image(image_path, model)仅接收两个参数并返回类别索引；调用方再用class_names[index]取名称。logits是未经归一化的分数，不称confidence。"),
("code",PRE+"print('torch',torch.__version__,'PIL ready')"),
("md","## 1. 准备模型、类别名和预处理\n预测预处理必须与训练时相同；输入张量需要batch维。"),
("code",PRE+CLASS+PREPROCESS+"""
class_names=['cloudy','rainy','sunny']
device=torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model=WeatherNet(num_classes if False else 3).to(device).eval()
print('device:',device,'classes:',class_names)"""),
("md","## 2. 实现官方接口predict_image(image_path, model)\n模型输出的是logits（未归一化分数），最大logit不是置信概率。官方函数只收图片路径和模型两个参数，只返回整数类别索引；类别名称由调用处通过class_names映射。输入张量与模型放在同一device。"),
("code",PRE+CLASS+PREPROCESS+"""
def predict_image(image_path,model):
    image=Image.open(image_path).convert('RGB')
    device=next(model.parameters()).device
    x=preprocess(image).unsqueeze(0).to(device)
    model.eval()
    with torch.no_grad():
        logits=model(x)
        predicted_index=int(torch.argmax(logits,dim=1).item())
    return predicted_index
# 官方调用接口：先取索引，再由调用者映射名称
os.makedirs('day19_examples',exist_ok=True)
im=Image.new('RGB',(48,48),(240,240,245));ImageDraw.Draw(im).ellipse((10,8,38,36),fill=(245,190,20))
im.save('day19_examples/synthetic_sunny.png')
index=predict_image('day19_examples/synthetic_sunny.png',model)
print('预测索引:',index,'类别:',class_names[index])"""),
("md","## 预测函数检查清单\n- 路径读图失败时会抛出明确文件异常。\n- RGB转换和resize/normalize与训练保持一致。\n- 单张图通过unsqueeze增加batch维。\n- 模型、输入在同一device。\n- eval和no_grad都要使用。\n- 函数返回Python整数类别索引；调用处用class_names[index]映射名称。")]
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
# <4> 求每行最大logit对应的类别索引（logit不是置信概率）
max_logit,index=torch.⦇max⦈(scores,dim=1)
# <5> Tensor标量转Python整数
print(int(index.⦇item⦈()),float(max_logit.item()))"""),]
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
class_names=['cloudy','rainy','sunny'];model=WeatherNet(3).eval()
def predict_image(image_path,model):
    # <1> 读取图片并转RGB
    ⟦image=Image.open(image_path).convert('RGB')⟧
    # <2> 取得模型所在设备，预处理并增加batch维后迁移
    ⟦device=next(model.parameters()).device; x=preprocess(image).unsqueeze(0).to(device)⟧
    model.eval()
    with torch.no_grad():
        # <3> 前向得到logits并返回最大值所在类别索引
        ⟦index=int(torch.argmax(model(x),dim=1).item())⟧
    return index
os.makedirs('day19_examples',exist_ok=True)
Image.new('RGB',(40,40),(100,120,150)).save('day19_examples/input.png')
index=predict_image('day19_examples/input.png',model)
print(index,class_names[index])"""),]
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
def predict_image(image_path,model):
    # <1> 读图并转RGB
    image=⟦Image.open(image_path).convert('RGB')⟧
    # <2> preprocess、增加batch并迁移到model.device
    x=⟦preprocess(image).unsqueeze(0).to(next(model.parameters()).device)⟧
    model.eval()
    with torch.no_grad():
        # <3> 返回logits最大值所在类别索引（Python int）
        index=⟦int(torch.argmax(model(x),dim=1).item())⟧
    return index"""),
("code","""os.makedirs('day19_examples',exist_ok=True)
Image.new('RGB',(42,30),(250,180,20)).save('day19_examples/a.png')
Image.new('RGB',(30,48),(100,130,160)).save('day19_examples/b.png')
# <4> 只传官方要求的两个参数，索引再映射类别名
index=predict_image('day19_examples/a.png',model)
⟦assert type(index) is int and 0 <= index < len(class_names)⟧
print('预测索引:',index,'类别:',class_names[index])""")]
TEST=[("md","# 08 限时测试 · Day19（30分钟）\n"+NOTE+"\n\n完成单图预测函数及batch shape断言。"),
("code",PRE+CLASS+PREPROCESS+"""
model=WeatherNet(3).eval(); names=['c','r','s']
def predict_image(image_path,model):
    # <1> 读图、RGB、预处理、batch维、model.device
    x=⟦preprocess(Image.open(image_path).convert('RGB')).unsqueeze(0).to(next(model.parameters()).device)⟧
    with torch.no_grad():
        # <2> 前向预测
        logits=⟦model(x)⟧
        # <3> 返回最大logit对应的类别索引
        index=⟦int(torch.argmax(logits,dim=1).item())⟧
    return index"""),
("code","""os.makedirs('day19_test',exist_ok=True)
Image.new('RGB',(20,32),(20,100,220)).save('day19_test/x.png')
index=predict_image('day19_test/x.png',model)
# <4> 验证返回Python整数且落在类别索引范围内
⟦assert type(index) is int and 0 <= index < len(names)⟧
print(index,names[index])""")]
DAY={"id":"day19-pytorch-predict","module":"module2","day":19,"title":"独立编写PyTorch单图像预测函数","difficulty":"进阶","minutes":210,"dest":"模块二专项训练/Day19_单图预测",
"lesson":LESSON,"demo_extra":DEMO,"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day19 · 单图像预测\n\n按官方接口实现`predict_image(image_path, model)`，只返回Python整数类别索引；调用处负责映射`class_names[index]`。logits是未归一化分数，不称作confidence。输入图片为合成数据，不代表真实天气识别能力。\n"}
if __name__=='__main__':
 rel,tea,spec=build_day(DAY);print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
