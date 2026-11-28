"""Day17 PyTorch损失、优化器与五步训练循环（CPU小批次可执行）。"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa:E402

NOTE="> 校内教学复刻版 · Day17模型训练。训练数据由随机Tensor合成，不代表真实天气分类效果。"
PRE="import torch\nimport torch.nn as nn\nimport torch.optim as optim\ntorch.manual_seed(17)\n"
CLASS="""class TinyCNN(nn.Module):
    def __init__(self, classes=3):
        super().__init__()
        self.conv1=nn.Conv2d(3,12,5,padding=2)
        self.pool=nn.MaxPool2d(2)
        self.conv2=nn.Conv2d(12,24,5,padding=2)
        self.fc=nn.Linear(24*50*50,classes)
    def forward(self,x):
        x=self.pool(torch.relu(self.conv1(x)))
        x=self.pool(torch.relu(self.conv2(x)))
        return self.fc(x.reshape(x.size(0),-1))
"""
LESSON=[("md","# Day17 · 神经网络训练五步\n"+NOTE+"\n\n"
"训练核心：预测→loss→清梯度→反向传播→更新参数。\n\n"
"```python\npred = model(X)\nloss = loss_fn(pred, y)\noptimizer.zero_grad()\nloss.backward()\noptimizer.step()\n```\n"
"CrossEntropyLoss输入是未softmax的logits，标签为LongTensor类别编号。学习率`lr=1e-4`是本练习设定；训练数据是随机Tensor，仅验证代码能运行。"),
("code",PRE+"print('torch',torch.__version__,'cuda',torch.cuda.is_available())"),
("md","## 1. 数据、模型、损失和优化器\nX形状(B,3,200,200)，y形状(B,)，每项是0到类别数减1。"),
("code",PRE+CLASS+"""
torch.manual_seed(4)
X=torch.randn(2,3,200,200)
y=torch.tensor([0,2],dtype=torch.long)
model=TinyCNN(classes=3)
loss_fn=nn.CrossEntropyLoss()
optimizer=optim.SGD(model.parameters(),lr=1e-4)
print('X:',tuple(X.shape),'y:',tuple(y.shape),'model输出:',tuple(model(X).shape))"""),
("md","## 2. 五步循环与参数更新\n更新前复制一份权重，运行一步后比较参数，证明optimizer确实更新了模型。"),
("code",PRE+CLASS+"""
torch.manual_seed(4)
X=torch.randn(2,3,200,200); y=torch.tensor([0,2],dtype=torch.long)
model=TinyCNN(); loss_fn=nn.CrossEntropyLoss(); optimizer=optim.SGD(model.parameters(),lr=1e-4)
before=model.conv1.weight.detach().clone()
pred=model(X)                         # 1 前向预测
loss=loss_fn(pred,y)                   # 2 计算损失
optimizer.zero_grad()                  # 3 清理旧梯度
loss.backward()                        # 4 反向传播
optimizer.step()                       # 5 更新参数
delta=(model.conv1.weight.detach()-before).abs().sum().item()
print('loss:',round(loss.item(),4),'权重变化:',delta)
assert torch.isfinite(loss) and delta > 0"""),
("md","## 3. model.train与epoch/batch\n训练前调用`model.train()`；多个batch循环复用同一模型和优化器。每个epoch完整遍历训练集。"),
("code",PRE+CLASS+"""
model=TinyCNN(); loss_fn=nn.CrossEntropyLoss(); optimizer=optim.SGD(model.parameters(),lr=1e-4)
model.train()
for epoch in range(2):
    X=torch.randn(2,3,200,200); y=torch.tensor([epoch%3,(epoch+1)%3],dtype=torch.long)
    pred=model(X); loss=loss_fn(pred,y)
    optimizer.zero_grad(); loss.backward(); optimizer.step()
    print('epoch',epoch+1,'loss',round(loss.item(),4))"""),
("md","## 4. 正确率统计\nargmax得到预测类别；与y逐项比较，`.float().mean()`是准确率。"),
("code",PRE+CLASS+"""
model=TinyCNN(); X=torch.randn(4,3,200,200); y=torch.tensor([0,1,2,1])
with torch.no_grad():
    pred=model(X).argmax(dim=1)
acc=(pred==y).float().mean().item()
print('pred:',pred.tolist(),'accuracy:',round(acc,3))"""),
("md","## 训练中常见故障\n- 忘了zero_grad：梯度会累加。\n- 忘了step：只算梯度、不更新权重。\n- 标签必须是类别索引LongTensor，不能是float。\n- logits第一维batch数必须与标签数相同。\n- eval/no_grad用于验证推理，不用于需要反向传播的训练阶段。")]
DEMO=[("md","教师演示建议：先跳过optimizer.step再比较参数，观察delta=0；恢复step。再演示不zero_grad会累加梯度。"),
("code",PRE+CLASS+"""
model=TinyCNN(); X=torch.randn(2,3,200,200); y=torch.tensor([0,1])
loss_fn=nn.CrossEntropyLoss(); opt=optim.SGD(model.parameters(),lr=1e-4)
before=model.fc.weight.detach().clone()
logits=model(X);loss=loss_fn(logits,y)
opt.zero_grad();loss.backward()
print('step前梯度范数:',round(model.fc.weight.grad.norm().item(),5))
opt.step()
print('step后参数变化:',(model.fc.weight.detach()-before).abs().sum().item())""")]
FILL_FN=[("md","# 03 函数名填空\n"+NOTE+"\n\n只填PyTorch损失/优化器/方法名。"),
("code",PRE+CLASS+"""
model=TinyCNN();X=torch.randn(2,3,200,200);y=torch.tensor([0,1])
# <1> 分类交叉熵损失函数
loss_fn=nn.⦇CrossEntropyLoss⦈()
# <2> 随机梯度下降优化器
optimizer=optim.⦇SGD⦈(model.parameters(),lr=1e-4)
pred=model(X);loss=loss_fn(pred,y)
# <3> 梯度反向传播
loss.⦇backward⦈()
optimizer.step()
print(round(loss.item(),3))"""),
("code","""# <4> 清空上一步梯度
optimizer.⦇zero_grad⦈()
# <5> 训练阶段设置模型为train模式
model.⦇train⦈()
print('ready')"""),]
FILL_ARG=[("md","# 04 参数填空\n"+NOTE+"\n\n补齐学习率、batch目标标签和训练数据形状。"),
("code",PRE+CLASS+"""
model=TinyCNN(classes=3)
optimizer=optim.SGD(model.parameters(),lr=⦃1e-4⦄)
loss_fn=nn.CrossEntropyLoss()
# <1> batch里2张RGB的200×200图片
X=torch.randn(⦃2,3,200,200⦄)
# <2> 标签是LongTensor类别编号
labels=torch.tensor(⦃[0,2]⦄,dtype=torch.long)
logits=model(X);loss=loss_fn(logits,labels)
print(logits.shape,labels.shape,round(loss.item(),3))"""),
("code","""# <3> SGD学习率为0.0001
opt=optim.SGD(model.parameters(),lr=⦃1e-4⦄)
pred=model(X);loss=loss_fn(pred,labels)
opt.zero_grad();loss.backward();opt.step()
print('loss finite:',bool(torch.isfinite(loss)))"""),]
FILL_CODE=[("md","# 05 完整代码补全\n"+NOTE+"\n\n补齐训练循环中缺失语句。"),
("code",PRE+CLASS+"""
model=TinyCNN();X=torch.randn(2,3,200,200);y=torch.tensor([0,1])
loss_fn=nn.CrossEntropyLoss();opt=optim.SGD(model.parameters(),lr=1e-4)
# <1> 模型前向输出预测分数
⟦pred=model(X)⟧
# <2> 计算损失
⟦loss=loss_fn(pred,y)⟧
print(round(loss.item(),4))"""),
("code","""# <3> 清梯度、反传、更新参数（按顺序）
⟦opt.zero_grad()⟧
⟦loss.backward()⟧
⟦opt.step()⟧
assert torch.isfinite(loss)
print('五步训练完成')""")]
BUGS=[("md","# 06 错误修复\n"+NOTE+"\n\n纠正标签/形状/训练阶段错误，并验证。"),
("md","### 错误1：CrossEntropy标签类型应为Long而不是Float"),("code","""import torch
import torch.nn as nn
logits=torch.randn(3,4)
y=torch.tensor([0.,1.,2.],dtype=torch.float32)
loss=nn.CrossEntropyLoss()(logits,y)
assert torch.isfinite(loss)
print('修复1')"""),
("md","### 错误2：logits的batch与标签batch不匹配"),("code","""import torch
import torch.nn as nn
logits=torch.randn(2,3);y=torch.tensor([0,1,2])
loss=nn.CrossEntropyLoss()(logits,y)
assert torch.isfinite(loss)
print('修复2')"""),
("md","### 错误3：在no_grad上下文中反向传播"),("code","""import torch
p=torch.nn.Parameter(torch.tensor(2.0))
with torch.no_grad():
    loss=p*p
torch.autograd.backward(loss)
assert p.grad is not None
print('修复3')"""),
("md","### 错误4：把优化器传入模型张量而不是参数可迭代对象"),("code","""import torch
p=torch.nn.Parameter(torch.ones(2))
opt=torch.optim.SGD(p,lr=0.1)
assert opt is not None
print('修复4')"""),
("md","### 错误5：CrossEntropy的类别数与标签索引范围不匹配"),("code","""import torch
import torch.nn as nn
logits=torch.randn(2,2);y=torch.tensor([0,2])
loss=nn.CrossEntropyLoss()(logits,y)
assert torch.isfinite(loss)
print('修复5')""")]
FIXED=[("md",""),("code","""import torch
import torch.nn as nn
logits=torch.randn(3,4)
y=torch.tensor([0,1,2],dtype=torch.long)
loss=nn.CrossEntropyLoss()(logits,y)
assert torch.isfinite(loss)
print('修复1')"""),
("md",""),("code","""import torch
import torch.nn as nn
logits=torch.randn(3,3);y=torch.tensor([0,1,2])
loss=nn.CrossEntropyLoss()(logits,y)
assert torch.isfinite(loss)
print('修复2')"""),
("md",""),("code","""import torch
p=torch.nn.Parameter(torch.tensor(2.0))
loss=p*p
loss.backward()
assert p.grad is not None
print('修复3')"""),
("md",""),("code","""import torch
p=torch.nn.Parameter(torch.ones(2))
opt=torch.optim.SGD([p],lr=0.1)
assert opt is not None
print('修复4')"""),
("md",""),("code","""import torch
import torch.nn as nn
logits=torch.randn(2,3);y=torch.tensor([0,2])
loss=nn.CrossEntropyLoss()(logits,y)
assert torch.isfinite(loss)
print('修复5')""")]
PRACTICE=[("md","# 07 独立实训 · 完成一个真实参数更新步骤\n"+NOTE+"\n\n使用小batch跑一次CNN训练，验证loss有限且权重确实改变。"),
("code",PRE+CLASS+"""
model=TinyCNN();X=torch.randn(2,3,200,200);y=torch.tensor([0,2],dtype=torch.long)
loss_fn=nn.CrossEntropyLoss();opt=optim.SGD(model.parameters(),lr=1e-4)
before=model.conv1.weight.detach().clone()
# <1> 前向预测
pred=⟦model(X)⟧
# <2> 计算loss
loss=⟦loss_fn(pred,y)⟧
assert torch.isfinite(loss)"""),
("code","""# <3> 依次清梯度、反向传播、参数更新
⟦opt.zero_grad()⟧
⟦loss.backward()⟧
⟦opt.step()⟧
delta=(model.conv1.weight.detach()-before).abs().sum().item()
print('loss=',round(loss.item(),4),'weight delta=',delta)
assert delta>0""")]
TEST=[("md","# 08 限时测试 · Day17（30分钟）\n"+NOTE+"\n\n补齐交叉熵训练循环，检查梯度与参数变化。"),
("code",PRE+CLASS+"""
model=TinyCNN();X=torch.randn(2,3,200,200);y=torch.tensor([1,2])
criterion=nn.CrossEntropyLoss();optimizer=optim.SGD(model.parameters(),lr=1e-4)
# <1> 计算预测与损失
pred=⟦model(X)⟧
loss=⟦criterion(pred,y)⟧
before=model.fc.weight.detach().clone()"""),
("code","""# <2> 五步训练剩余步骤
⟦optimizer.zero_grad()⟧
⟦loss.backward()⟧
⟦optimizer.step()⟧
assert torch.isfinite(loss)
assert (model.fc.weight.detach()-before).abs().sum().item()>0
print('测试通过,loss=',round(loss.item(),4))""")]
DAY={"id":"day17-pytorch-training","module":"module2","day":17,"title":"PyTorch交叉熵、SGD与训练五步循环","difficulty":"进阶","minutes":210,
"dest":"模块二专项训练/Day17_模型训练","lesson":LESSON,"demo_extra":DEMO,
"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},
"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day17 · PyTorch模型训练\n\n交叉熵损失、SGD(lr=1e-4)、model.train、zero_grad/backward/step、epoch/batch和权重变化。默认随机Tensor仅用于验证训练代码流程，不代表天气分类准确率。CPU可执行小batch。\n"}
if __name__=='__main__':
 rel,tea,spec=build_day(DAY);print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
