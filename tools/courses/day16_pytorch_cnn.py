"""Day16 CNN网络结构与形状计算：复刻模块二3x200x200到24x50x50。"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa:E402

NOTE="> 校内教学复刻版 · Day16 CNN。PDF明确的通道/核/全连接维度按任务要求；中间层是教学实现。"
PRE="import torch\nimport torch.nn as nn\n"
CLASS="""class WeatherCNN(nn.Module):
    def __init__(self, num_classes=3):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 12, kernel_size=5, padding=2)
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        self.conv2 = nn.Conv2d(12, 24, kernel_size=5, padding=2)
        self.fc = nn.Linear(24 * 50 * 50, num_classes)
    def forward(self, x):
        x = self.pool(torch.relu(self.conv1(x)))
        x = self.pool(torch.relu(self.conv2(x)))
        x = x.view(x.size(0), -1)
        return self.fc(x)
"""
LESSON=[
("md","# Day16 · CNN网络结构与Tensor形状\n"+NOTE+"\n\n"
"**目标**：理解nn.Module、Conv2d、ReLU、MaxPool2d、Flatten/Linear；能逐层打印shape并核对全连接输入。\n\n"
"PDF要求：输入3×200×200，第一卷积3→12、卷积核5×5，池化2×2；第二卷积12→24、卷积核5×5；全连接输入24×50×50。\n"
"为了保持200×200尺寸，卷积padding=2是教学复刻设置（5×5核两侧补2）。两个池化层各减半，输出24×50×50，展平60000。"),
("code",PRE+"print('torch',torch.__version__,'cuda',torch.cuda.is_available())"),
("md","## 1. 定义网络类\n`__init__`声明层；`forward`描述数据流。batch维B始终放在最前面。"),
("code",PRE+CLASS+"""
model=WeatherCNN(num_classes=3)
x=torch.randn(2,3,200,200)
# 分层运行以便观察每层输出尺寸
h1=model.pool(torch.relu(model.conv1(x)))
h2=model.pool(torch.relu(model.conv2(h1)))
flat=h2.view(h2.size(0),-1)
logits=model.fc(flat)
print('输入:',tuple(x.shape))
print('conv1+pool:',tuple(h1.shape))
print('conv2+pool:',tuple(h2.shape))
print('展平:',tuple(flat.shape),'输出:',tuple(logits.shape))"""),
("md","## 2. 手算形状\n卷积输出高宽公式：`(H+2P-K)/S+1`；本课H=200,P=2,K=5,S=1，所以卷积后仍200。"
"MaxPool2d(2)将高宽减半：200→100→50。展平维度`24*50*50=60000`。"),
("code",PRE+"""
model=WeatherCNN()
with torch.no_grad():
    out=model(torch.zeros(1,3,200,200))
print('logits shape:',tuple(out.shape))
print('fc输入特征数:',model.fc.in_features)
print('参数总量:',sum(p.numel() for p in model.parameters()))"""),
("md","## 3. 通道、batch与类别数\n`Conv2d`输入为`(B,C,H,W)`；`in_channels`必须等于C。输出层每个数对应一个类别分数logit。"),
("code",PRE+CLASS+"""
model=WeatherCNN(num_classes=4)
for b in (1,3):
    scores=model(torch.randn(b,3,200,200))
    print('batch=',b,'logits=',tuple(scores.shape))"""),
("md","## 易错点\n- 漏batch维会把通道维当batch；通常输入BCHW。\n- Conv2d的in_channels与输入C必须相同。\n- 全连接in_features要与展平后维度一致。\n- `view(x.size(0),-1)`保留batch，只展平每张图。\n"
"这个CNN的线性层参数较多；Day20的快速训练会用小batch和少量epoch，CPU/GPU均可尝试。"),]
DEMO=[("md","【教师演示】将fc输入故意改成24×25×25，运行后看矩阵乘法尺寸错误，再恢复到60000。"),
("code",PRE+CLASS+"""
model=WeatherCNN()
x=torch.randn(1,3,200,200)
with torch.no_grad():
    y=model(x)
print('单张图片分类分数:',tuple(y.shape),'有限值:',bool(torch.isfinite(y).all()))""")]
FILL_FN=[("md","# 03 函数名填空\n"+NOTE+"\n\n补齐PyTorch层/函数名。"),
("code",PRE+"""
# <1> 所有自定义网络都继承nn.Module
class Tiny(nn.⦇Module⦈):
    def __init__(self):
        super().__init__()
        self.conv=nn.⦇Conv2d⦈(3,12,kernel_size=5,padding=2)
        self.pool=nn.⦇MaxPool2d⦈(2)
    def forward(self,x):
        return self.pool(torch.⦇relu⦈(self.conv(x)))
net=Tiny();print(net(torch.zeros(1,3,20,20)).shape)"""),
("code","""# <4> 增加全连接层
fc=nn.⦇Linear⦈(24*50*50,3)
# <5> 把(B,C,H,W)展平成(B,features)
h=torch.zeros(2,24,50,50)
flat=h.⦇view⦈(h.size(0),-1)
print(flat.shape,fc(flat).shape)"""),]
FILL_ARG=[("md","# 04 参数填空\n"+NOTE+"\n\n补上通道数、卷积核、padding、池化与全连接维度。"),
("code",PRE+"""
# <1> 输入3通道，输出12通道，5x5卷积，padding=2
in_ch=⦃3⦄
out_ch=⦃12⦄
kernel=⦃5⦄
pad=⦃2⦄
conv1=nn.Conv2d(in_ch,out_ch,kernel_size=kernel,padding=pad)
# <2> 2x2最大池化
pool=nn.MaxPool2d(kernel_size=⦃2⦄)
x=torch.zeros(1,3,200,200)
h=pool(conv1(x));print(h.shape)"""),
("code","""# <3> 第二层通道12->24
c2_in=⦃12⦄
c2_out=⦃24⦄
conv2=nn.Conv2d(c2_in,c2_out,kernel_size=5,padding=2)
h2=pool(conv2(torch.zeros(1,12,100,100)))
# <4> 全连接输入为24*50*50，输出3类
fc_in=⦃24*50*50⦄
classes=⦃3⦄
fc=nn.Linear(fc_in,classes)
print(h2.shape,fc(h2.reshape(1,-1)).shape)"""),]
FILL_CODE=[("md","# 05 完整代码补全\n"+NOTE+"\n\n每空是一条完整语句。"),
("code",PRE+"""
class SmallCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1=nn.Conv2d(3,12,5,padding=2)
        self.pool=nn.MaxPool2d(2)
        self.conv2=nn.Conv2d(12,24,5,padding=2)
        self.fc=nn.Linear(60000,3)
    def forward(self,x):
        # <1> 第一层卷积、ReLU和池化
        ⟦x=self.pool(torch.relu(self.conv1(x)))⟧
        # <2> 第二层卷积、ReLU和池化
        ⟦x=self.pool(torch.relu(self.conv2(x)))⟧
        return self.fc(x.reshape(x.size(0),-1))
model=SmallCNN()
print(model(torch.zeros(2,3,200,200)).shape)"""),
("code","""# <3> 检查第二层池化输出通道与空间尺寸
with torch.no_grad():
    y=model(torch.randn(1,3,200,200))
⟦assert y.shape==(1,3)⟧
print('输出类别数:',y.shape[1])"""),]
BUGS=[("md","# 06 错误修复\n"+NOTE+"\n\n每个错误模型必须实际触发错误；修正代码须运行。"),
("md","### 错误1：输入通道数不匹配"),("code","""import torch
import torch.nn as nn
conv=nn.Conv2d(3,12,5,padding=2)
y=conv(torch.zeros(1,1,32,32))
assert y.shape[1]==12
print('修复1')"""),
("md","### 错误2：5x5卷积无padding导致尺寸变小，fc按错误shape配置"),("code","""import torch
import torch.nn as nn
conv=nn.Conv2d(3,12,5,padding=0)
pool=nn.MaxPool2d(2)
h=pool(conv(torch.zeros(1,3,200,200)))
conv2=nn.Conv2d(12,24,5,padding=0)
h=pool(conv2(h))
fc=nn.Linear(60000,3)
y=fc(h.reshape(1,-1))
assert y.size(1)==3
print('修复2')"""),
("md","### 错误3：卷积层输入通道与前一层输出不一致"),("code","""import torch
import torch.nn as nn
c1=nn.Conv2d(3,12,5,padding=2)
c2=nn.Conv2d(24,24,5,padding=2)
y=c2(c1(torch.zeros(1,3,40,40)))
assert y.shape[1]==24
print('修复3')"""),
("md","### 错误4：view后忘了保留batch维"),("code","""import torch
h=torch.zeros(2,24,50,50)
flat=h.view(-1)
assert flat.shape==(2,60000)
print('修复4')"""),
("md","### 错误5：全连接输出类别数不等于数据集类别数"),("code","""import torch
import torch.nn as nn
fc=nn.Linear(100,3)
x=torch.zeros(2,100)
logits=fc(x)
assert logits.shape==(2,4)
print('修复5')""")]
FIXED=[("md",""),("code","""import torch
import torch.nn as nn
conv=nn.Conv2d(3,12,5,padding=2)
y=conv(torch.zeros(1,3,32,32))
assert y.shape[1]==12
print('修复1')"""),
("md",""),("code","""import torch
import torch.nn as nn
conv=nn.Conv2d(3,12,5,padding=2)
pool=nn.MaxPool2d(2)
h=pool(conv(torch.zeros(1,3,200,200)))
conv2=nn.Conv2d(12,24,5,padding=2)
h=pool(conv2(h))
fc=nn.Linear(60000,3)
y=fc(h.reshape(h.size(0),-1))
assert y.size(0)==1 and y.size(1)==3
print('修复2')"""),
("md",""),("code","""import torch
import torch.nn as nn
c1=nn.Conv2d(3,12,5,padding=2)
c2=nn.Conv2d(12,24,5,padding=2)
y=c2(c1(torch.zeros(1,3,40,40)))
assert y.shape[1]==24
print('修复3')"""),
("md",""),("code","""import torch
h=torch.zeros(2,24,50,50)
flat=h.view(h.size(0),-1)
assert flat.shape==(2,60000)
print('修复4')"""),
("md",""),("code","""import torch
import torch.nn as nn
fc=nn.Linear(100,4)
x=torch.zeros(2,100)
logits=fc(x)
assert logits.shape==(2,4)
print('修复5')""")]
PRACTICE=[("md","# 07 独立实训 · 构建并检查CNN形状\n"+NOTE+"\n\n复现规定CNN，从输入开始打印层形状并检查60000维。"),
("code",PRE+CLASS+"""
model=WeatherCNN(num_classes=3)
x=torch.zeros(1,3,200,200)
# <1> 第一卷积+ReLU+池化
h1=⟦model.pool(torch.relu(model.conv1(x)))⟧
# <2> 第二卷积+ReLU+池化
h2=⟦model.pool(torch.relu(model.conv2(h1)))⟧
assert h1.shape==(1,12,100,100) and h2.shape==(1,24,50,50)
print(h1.shape,h2.shape)"""),
("code","""# <3> 展平时保留batch维
flat=⟦h2.view(h2.size(0),-1)⟧
# <4> 输入fc得到类别分数
scores=⟦model.fc(flat)⟧
assert flat.size(0)==1 and flat.size(1)==60000 and scores.size(1)==3
print('通过:',flat.shape,scores.shape)""")]
TEST=[("md","# 08 限时测试 · Day16（25分钟）\n"+NOTE+"\n\n独立定义CNN forward并核对输出。"),
("code",PRE+"""
class TestNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.c1=nn.Conv2d(3,12,kernel_size=5,padding=2)
        self.pool=nn.MaxPool2d(2)
        self.c2=nn.Conv2d(12,24,kernel_size=5,padding=2)
        self.fc=nn.Linear(24*50*50,3)
    def forward(self,x):
        # <1> 卷积、激活与池化
        x=⟦self.pool(torch.relu(self.c1(x)))⟧
        # <2> 第二层卷积、激活与池化
        x=⟦self.pool(torch.relu(self.c2(x)))⟧
        # <3> 展平保留batch维
        x=⟦x.reshape(x.size(0),-1)⟧
        return self.fc(x)
net=TestNet()
y=net(torch.zeros(2,3,200,200))
assert y.shape==(2,3)
print('Day16完成:',y.shape)""")]
DAY={"id":"day16-pytorch-cnn","module":"module2","day":16,"title":"PyTorch CNN结构、卷积池化与特征维度","difficulty":"进阶","minutes":210,
"dest":"模块二专项训练/Day16_CNN结构","lesson":LESSON,"demo_extra":DEMO,
"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},
"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day16 · CNN结构\n\n按要求输入3×200×200，conv 3→12→24、kernel=5、padding=2、pool=2，得到24×50×50并展平为60000。padding与中间教学层设计已标注；所有例子在CPU运行。\n"}
if __name__=='__main__':
 rel,tea,spec=build_day(DAY);print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
