"""题库 · PyTorch 70题 (Day14-Day20)。仅CPU小Tensor/微型网络，禁止完整训练重负载。"""
from common import PRE, q
PT = "import torch\nimport torch.nn as nn\nimport torch.optim as optim\n"

Q = [
# Tensor基础 12
q("pt-01",14,"PyTorch/Tensor基础","blank",PT+"""
x=torch.____([[1,2],[3,4]])
print(tuple(x.shape),str(x.dtype))""","tensor",expected="(2, 2) torch.int64",accepted=["tensor"],why="torch.tensor将列表转Tensor"),
q("pt-02",14,"PyTorch/Tensor基础","output",PT+"""
x=torch.zeros((2,3))
print(tuple(x.shape),float(x.sum()))""","(2, 3) 0.0",why="zeros创建全零张量"),
q("pt-03",14,"PyTorch/Tensor基础","blank",PT+"""
x=torch.____((2,2),dtype=torch.int32)
print(x.dtype,x.numel())""","ones",expected="torch.int32 4",accepted=["ones"],why="ones填充为1"),
q("pt-04",14,"PyTorch/Tensor基础","output",PT+"""
x=torch.arange(6).reshape(2,3)
print(x[1,2].item())""","5",why="二维索引先行后列"),
q("pt-05",14,"PyTorch/Tensor基础","blank",PT+"""
x=torch.arange(6).____(2,3)
print(x.tolist())""","reshape",expected="[[0, 1, 2], [3, 4, 5]]",accepted=["reshape","view"],why="元素总数需要保持不变"),
q("pt-06",14,"PyTorch/Tensor基础","output",PT+"""
x=torch.tensor([[1,2,3],[4,5,6]])
print(x[:,1].tolist())""","[2, 5]",why="冒号选取整行/列"),
q("pt-07",14,"PyTorch/Tensor基础","blank",PT+"""
x=torch.tensor([2.0,4.0])
print(float(x.____()))""","mean",expected="3.0",accepted=["mean"],why="张量均值"),
q("pt-08",14,"PyTorch/Tensor基础","output",PT+"""
x=torch.tensor([1,2,3],dtype=torch.float32)
print(str(x.dtype),x.tolist())""","torch.float32 [1.0, 2.0, 3.0]",why="dtype决定元素类型"),
q("pt-09",14,"PyTorch/Tensor基础","blank",PT+"""
x=torch.arange(12)
y=x.____(3,4)
print(tuple(y.shape))""","view",expected="(3, 4)",accepted=["view","reshape"],why="view/reshape改变张量外形"),
q("pt-10",14,"PyTorch/Tensor基础","output",PT+"""
x=torch.tensor([[1,2],[3,4]])
print(x.ndim,x.numel())""","2 4",why="ndim维数，numel元素数"),
q("pt-11",14,"PyTorch/Tensor基础","blank",PT+"""
x=torch.tensor([7,8])
y=x.____(0)
print(tuple(y.shape))""","unsqueeze",expected="(1, 2)",accepted=["unsqueeze"],why="增加长度为1的维度"),
q("pt-12",14,"PyTorch/Tensor基础","output",PT+"""
x=torch.arange(6).reshape(2,3).unsqueeze(0)
print(tuple(x.squeeze(0).shape))""","(2, 3)",why="squeeze移除指定的长度1维"),
# Tensor维度与设备 10
q("pt-13",14,"PyTorch/维度设备","blank",PT+"""
x=torch.tensor([[0.1,0.8,0.1]])
print(torch.____(x,dim=1).tolist())""","argmax",expected="[1]",accepted=["argmax"],why="argmax取每行最大类别索引"),
q("pt-14",14,"PyTorch/维度设备","output",PT+"""
x=torch.tensor([[0.1,0.8,0.1]])
v,i=torch.max(x,dim=1)
print(round(v.item(),1),i.item())""","0.8 1",why="max返回最大值和索引"),
q("pt-15",14,"PyTorch/维度设备","blank",PT+"""
image=torch.zeros(3,28,28)
batch=image.____(0)
print(tuple(batch.shape))""","unsqueeze",expected="(1, 3, 28, 28)",accepted=["unsqueeze"],why="CNN需batch-first四维输入"),
q("pt-16",14,"PyTorch/维度设备","output",PT+"""
x=torch.arange(24).reshape(2,3,4)
print(x.flatten(1).shape)""","torch.Size([2, 12])",why="flatten(1)保留batch维"),
q("pt-17",14,"PyTorch/维度设备","blank",PT+"""
device=torch.device('____')
x=torch.ones(2).to(device)
print(x.device.type)""","cpu",expected="cpu",accepted=["cpu"],why="CPU总是可选设备"),
q("pt-18",14,"PyTorch/维度设备","output",PT+"""
arr=torch.tensor([1.,2.])
print(arr.device.type)""","cpu",why="普通torch.tensor默认在CPU"),
q("pt-19",14,"PyTorch/维度设备","blank",PT+"""
x=torch.ones(2,3)
print(x.____(0).tolist())""","sum",expected="[2.0, 2.0, 2.0]",accepted=["sum"],why="axis/dim=0沿第一维聚合"),
q("pt-20",14,"PyTorch/维度设备","output",PT+"""
x=torch.arange(6).reshape(2,3)
print(x.sum(dim=1).tolist())""","[3, 12]",why="dim=1对每行聚合"),
q("pt-21",14,"PyTorch/维度设备","blank",PT+"""
x=torch.ones(2,3,4)
print(x.____(0,2,1).shape)""","permute",expected="torch.Size([2, 4, 3])",accepted=["permute"],why="permute重新排列维度顺序"),
q("pt-22",14,"PyTorch/维度设备","output",PT+"""
x=torch.arange(3).float()
print((x+1).tolist())""","[1.0, 2.0, 3.0]",why="Tensor支持逐元素运算"),
# 数据集及DataLoader 10
q("pt-23",15,"PyTorch/DataLoader","blank",PT+"""
from torch.utils.data import TensorDataset
x=torch.zeros(4,3);y=torch.arange(4)
ds=____(x,y)
print(len(ds),ds[2][1].item())""","TensorDataset",expected="4 2",accepted=["TensorDataset"],why="TensorDataset配对样本和标签"),
q("pt-24",15,"PyTorch/DataLoader","output",PT+"""
from torch.utils.data import TensorDataset,DataLoader
x=torch.arange(10).reshape(5,2);y=torch.arange(5)
loader=DataLoader(TensorDataset(x,y),batch_size=2,shuffle=False)
a,b=next(iter(loader))
print(tuple(a.shape),b.tolist())""","(2, 2) [0, 1]",why="DataLoader按batch返回数据和标签"),
q("pt-25",15,"PyTorch/DataLoader","blank",PT+"""
from torch.utils.data import TensorDataset,random_split
ds=TensorDataset(torch.arange(10))
a,b=random_split(ds,[8,2],generator=torch.Generator().____(1))
print(len(a),len(b))""","manual_seed",expected="8 2",accepted=["manual_seed"],why="固定随机种子让划分可复现"),
q("pt-26",15,"PyTorch/DataLoader","output",PT+"""
from torchvision import transforms
from PIL import Image
x=transforms.ToTensor()(Image.new('RGB',(12,8)))
print(tuple(x.shape),str(x.dtype))""","(3, 8, 12) torch.float32",why="ToTensor转换成CHW float"),
q("pt-27",15,"PyTorch/DataLoader","blank",PT+"""
from torchvision import transforms
tr=transforms.Compose([transforms.Resize(____),transforms.ToTensor()])
from PIL import Image
print(tuple(tr(Image.new('RGB',(50,40))).shape))""","(32,32)",expected="(3, 32, 32)",accepted=["(32,32)","(32, 32)"],why="Resize目标尺寸为高宽"),
q("pt-28",15,"PyTorch/DataLoader","blank",PT+"""
from torchvision import transforms
x=torch.tensor([[[0.0]]])
# Normalize: (0-0.5)/0.5 = -1
print(float(transforms.Normalize((____,),(0.5,))(x)[0,0,0]))""","0.5",expected="-1.0",accepted=["0.5"],why="Normalize按通道使用mean和std"),
q("pt-29",15,"PyTorch/DataLoader","output",PT+"""
from torch.utils.data import TensorDataset,DataLoader
loader=DataLoader(TensorDataset(torch.arange(6)),batch_size=4)
print([len(b[0]) for b in loader])""","[4, 2]",why="最后一个batch可小于batch_size"),
q("pt-30",15,"PyTorch/DataLoader","blank",PT+"""
from torch.utils.data import TensorDataset,DataLoader
loader=DataLoader(TensorDataset(torch.arange(3)),batch_size=2,shuffle=____)
print(len(list(loader)))""","False",expected="2",accepted=["False"],why="验证阶段通常不打乱样本"),
q("pt-31",15,"PyTorch/DataLoader","output",PT+"""
from torchvision import transforms
from PIL import Image
tr=transforms.Compose([transforms.Resize((10,12)),transforms.ToTensor()])
print(list(tr(Image.new('RGB',(8,8))).shape[1:]))""","[10, 12]",why="输出shape中高宽顺序"),
q("pt-32",15,"PyTorch/DataLoader","blank",PT+"""
from torchvision import datasets
from PIL import Image
import tempfile,os
root=tempfile.mkdtemp();os.makedirs(os.path.join(root,'cat'));os.makedirs(os.path.join(root,'dog'))
Image.new('RGB',(4,4)).save(os.path.join(root,'cat','a.png'))
Image.new('RGB',(4,4)).save(os.path.join(root,'dog','b.png'))
print(datasets.____(root).classes)""","ImageFolder",expected="['cat', 'dog']",accepted=["ImageFolder"],why="ImageFolder按子目录自动生成类别"),
# CNN结构 12
q("pt-33",16,"PyTorch/CNN","blank",PT+"""
layer=nn.____(3,12,kernel_size=5,padding=2)
print(layer.in_channels,layer.out_channels)""","Conv2d",expected="3 12",accepted=["Conv2d"],why="卷积层输入输出通道"),
q("pt-34",16,"PyTorch/CNN","output",PT+"""
conv=nn.Conv2d(3,12,5,padding=2)
y=conv(torch.zeros(1,3,20,20))
print(tuple(y.shape))""","(1, 12, 20, 20)",why="padding=2保持5x5卷积的空间大小"),
q("pt-35",16,"PyTorch/CNN","blank",PT+"""
pool=nn.____(2)
y=pool(torch.zeros(1,12,20,20))
print(tuple(y.shape))""","MaxPool2d",expected="(1, 12, 10, 10)",accepted=["MaxPool2d"],why="2x2池化使高宽减半"),
q("pt-36",16,"PyTorch/CNN","output",PT+"""
x=torch.zeros(2,24,50,50)
print(x.reshape(x.size(0),-1).shape)""","torch.Size([2, 60000])",why="24*50*50=60000，每样本特征数"),
q("pt-37",16,"PyTorch/CNN","blank",PT+"""
fc=nn.Linear(24*50*50,____)
print(fc.out_features)""","4",expected="4",accepted=["4"],why="全连接输出维等于类别数"),
q("pt-38",16,"PyTorch/CNN","output",PT+"""
model=nn.Sequential(nn.Conv2d(3,12,3,padding=1),nn.ReLU())
print(model(torch.zeros(2,3,16,16)).shape)""","torch.Size([2, 12, 16, 16])",why="ReLU不改变张量shape"),
q("pt-39",16,"PyTorch/CNN","blank",PT+"""
x=torch.tensor([-1.0,0.0,2.0])
print(torch.____(x).tolist())""","relu",expected="[0.0, 0.0, 2.0]",accepted=["relu"],why="ReLU负数变0"),
q("pt-40",16,"PyTorch/CNN","output",PT+"""
x=torch.zeros(1,3,200,200)
a=nn.MaxPool2d(2)(nn.Conv2d(3,12,5,padding=2)(x))
b=nn.MaxPool2d(2)(nn.Conv2d(12,24,5,padding=2)(a))
print(tuple(a.shape),tuple(b.shape))""","(1, 12, 100, 100) (1, 24, 50, 50)",why="两次池化将200缩至50"),
q("pt-41",16,"PyTorch/CNN","blank",PT+"""
class Net(nn.Module):
 def __init__(self):
  super().__init__()
  self.fc=nn.Linear(24*50*50,3)
 def forward(self,x):
  x=x.____(x.size(0),-1)
  return self.fc(x)
print(Net()(torch.zeros(2,24,50,50)).shape)""","view",expected="torch.Size([2, 3])",accepted=["view","reshape"],why="展平保留batch维"),
q("pt-42",16,"PyTorch/CNN","output",PT+"""
fc=nn.Linear(60000,4)
print(fc.weight.shape)""","torch.Size([4, 60000])",why="Linear权重shape为(out_features,in_features)"),
q("pt-43",16,"PyTorch/CNN","blank",PT+"""
net=nn.Sequential(nn.Flatten(),nn.Linear(12,2))
x=torch.zeros(3,3,2,2)
print(net(x).____)""","shape",expected="torch.Size([3, 2])",accepted=["shape"],why="Flatten默认从batch后开始展平"),
q("pt-44",16,"PyTorch/CNN","output",PT+"""
print(torch.nn.Conv2d(3,12,5,padding=2).kernel_size)""","(5, 5)",why="kernel_size是卷积核高宽"),
# Loss与优化器 8
q("pt-45",17,"PyTorch/Loss","blank",PT+"""
loss=nn.____()(torch.tensor([[0.1,0.9]]),torch.tensor([1]))
print(round(loss.item(),3))""","CrossEntropyLoss",expected="0.371",accepted=["CrossEntropyLoss"],why="CrossEntropyLoss输入logits和类别索引"),
q("pt-46",17,"PyTorch/Loss","output",PT+"""
logits=torch.tensor([[0.0,2.0]])
y=torch.tensor([1])
print(nn.CrossEntropyLoss()(logits,y).item()>0)""","True",why="交叉熵损失是正值"),
q("pt-47",17,"PyTorch/Optimizer","blank",PT+"""
p=nn.Parameter(torch.tensor(1.0))
opt=optim.____([p],lr=0.1)
print(type(opt).__name__)""","SGD",expected="SGD",accepted=["SGD"],why="随机梯度下降优化器"),
q("pt-48",17,"PyTorch/Optimizer","output",PT+"""
p=nn.Parameter(torch.tensor(1.0));opt=optim.SGD([p],lr=0.1)
loss=p*p;opt.zero_grad();loss.backward();opt.step()
print(round(p.item(),2))""","0.8",why="梯度下降更新参数"),
q("pt-49",17,"PyTorch/Optimizer","blank",PT+"""
p=nn.Parameter(torch.tensor(2.0));opt=optim.SGD([p],lr=0.1)
loss=p*p
opt.____()
loss.backward();opt.step()
print(round(p.item(),2))""","zero_grad",expected="1.6",accepted=["zero_grad"],why="每个batch反传前清理旧梯度"),
q("pt-50",17,"PyTorch/Loss","output",PT+"""
p=nn.Parameter(torch.tensor(3.0));loss=p**2;loss.backward()
print(round(p.grad.item(),1))""","6.0",why="d(x^2)/dx=2x"),
q("pt-51",17,"PyTorch/Optimizer","blank",PT+"""
p=nn.Parameter(torch.tensor(1.0));opt=optim.SGD([p],lr=0.1)
loss=p*p;opt.zero_grad();loss.____();opt.step()
print(round(p.item(),1))""","backward",expected="0.8",accepted=["backward"],why="backward计算参数梯度"),
q("pt-52",17,"PyTorch/Optimizer","output",PT+"""
p=nn.Parameter(torch.tensor(1.0));opt=optim.SGD([p],lr=0.1)
loss=p*p;opt.zero_grad();loss.backward();opt.step()
print(p.grad.item()!=0)""","True",why="step后梯度仍在，下一轮需zero_grad"),
# 模型训练循环 8
q("pt-53",17,"PyTorch/训练循环","blank",PT+"""
x=torch.randn(2,3);model=nn.Linear(3,2)
optimizer=optim.SGD(model.parameters(),lr=0.1)
pred=model(x)
print(pred.____)""","shape",expected="torch.Size([2, 2])",accepted=["shape"],why="logits第一维是batch"),
q("pt-54",17,"PyTorch/训练循环","output",PT+"""
model=nn.Linear(2,2);x=torch.ones(3,2);y=model(x)
print(y.shape[0])""","3",why="batch大小沿第0维传递"),
q("pt-55",17,"PyTorch/训练循环","blank",PT+"""
model=nn.Linear(2,2);model.____()
print(model.training)""","train",expected="True",accepted=["train"],why="训练阶段开启train模式"),
q("pt-56",17,"PyTorch/训练循环","output",PT+"""
model=nn.Linear(2,2);x=torch.ones(3,2);y=torch.tensor([0,1,0])
loss=nn.CrossEntropyLoss()(model(x),y)
print(loss.ndim)""","0",why="默认交叉熵对batch取平均，得到标量"),
q("pt-57",17,"PyTorch/训练循环","blank",PT+"""
model=nn.Linear(2,2);x=torch.ones(2,2);y=torch.tensor([0,1])
opt=optim.SGD(model.parameters(),lr=0.01);loss=nn.CrossEntropyLoss()(model(x),y)
opt.zero_grad();loss.backward();opt.____()
print('updated')""","step",expected="updated",accepted=["step"],why="step应用梯度更新模型"),
q("pt-58",17,"PyTorch/训练循环","output",PT+"""
labels=torch.tensor([1,0,1,1])
pred=torch.tensor([1,1,1,0])
print((labels==pred).sum().item()/len(labels))""","0.5",why="accuracy=正确数/样本数"),
q("pt-59",17,"PyTorch/训练循环","blank",PT+"""
model=nn.Linear(2,2);x=torch.ones(2,2);y=torch.tensor([0,1])
opt=optim.SGD(model.parameters(),lr=0.1);criterion=nn.CrossEntropyLoss()
logits=model(x);loss=____(logits,y)
print(loss.item()>0)""","criterion",expected="True",accepted=["criterion","nn.CrossEntropyLoss()"],why="损失函数比较预测与标签"),
q("pt-60",17,"PyTorch/训练循环","output",PT+"""
model=nn.Linear(2,2);model.train()
print(model.training)""","True",why="train模式会影响Dropout/BatchNorm"),
# 评估保存加载 5
q("pt-61",18,"PyTorch/保存加载","blank",PT+"""
model=nn.Linear(2,2)
state=model.____()
print(len(state))""","state_dict",expected="2",accepted=["state_dict"],why="state_dict保存各层参数字典"),
q("pt-62",18,"PyTorch/保存加载","output",PT+"""
import io
m=nn.Linear(2,1);buf=io.BytesIO();torch.save(m.state_dict(),buf)
print(buf.tell()>0)""","True",why="state_dict可写入二进制缓冲区"),
q("pt-63",18,"PyTorch/保存加载","blank",PT+"""
import io
m=nn.Linear(2,1);buf=io.BytesIO();torch.save(m.state_dict(),buf);buf.seek(0)
w=torch.load(buf,map_location=____,weights_only=True)
print(len(w))""","'cpu'",expected="2",accepted=["'cpu'", '"cpu"'],why="map_location将权重映射到CPU"),
q("pt-64",18,"PyTorch/保存加载","output",PT+"""
m=nn.Linear(2,1).eval()
with torch.no_grad():y=m(torch.ones(1,2))
print(y.requires_grad)""","False",why="eval/no_grad推理不保留梯度图"),
q("pt-65",18,"PyTorch/保存加载","blank",PT+"""
scores=torch.tensor([[0.1,0.9],[0.7,0.3]])
pred=____(scores,dim=1)
print(pred.tolist())""","torch.argmax",expected="[1, 0]",accepted=["torch.argmax"],why="分类预测取最大logit类别"),
# 单图预测 5
q("pt-66",19,"PyTorch/单图预测","blank",PT+"""
from PIL import Image
im=Image.new('RGB',(16,16))
print(im.____)""","size",expected="(16, 16)",accepted=["size"],why="PIL尺寸顺序宽高"),
q("pt-67",19,"PyTorch/单图预测","output",PT+"""
x=torch.zeros(3,32,32).unsqueeze(0)
print(tuple(x.shape))""","(1, 3, 32, 32)",why="单张图补batch维"),
q("pt-68",19,"PyTorch/单图预测","blank",PT+"""
classes=['cloudy','rain','shine']
idx=torch.tensor(2)
print(classes[idx.____()])""","item",expected="shine",accepted=["item"],why="索引Tensor转换成Python整数"),
q("pt-69",19,"PyTorch/单图预测","output",PT+"""
logits=torch.tensor([[0.2,0.5,0.3]])
conf,idx=torch.max(logits,dim=1)
print(idx.item(),round(conf.item(),1))""","1 0.5",why="torch.max返回最高分及索引"),
q("pt-70",19,"PyTorch/单图预测","blank",PT+"""
model=nn.Linear(3,2).eval()
with torch.____():
    out=model(torch.ones(1,3))
print(out.requires_grad)""","torch.no_grad",expected="False",accepted=["torch.no_grad"],why="推理不用保留梯度图"),
]
