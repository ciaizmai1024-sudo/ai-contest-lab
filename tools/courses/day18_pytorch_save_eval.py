"""Day18 PyTorch评估、state_dict保存和安全加载。"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa:E402
NOTE="> 校内教学复刻版 · Day18评估与模型文件。示例权重由当前Notebook训练步骤真实产生。"
PRE="import os\nimport torch\nimport torch.nn as nn\nimport torch.optim as optim\ntorch.manual_seed(18)\n"
CLASS="""class TinyWeather(nn.Module):
    def __init__(self, nclass=3):
        super().__init__()
        self.conv=nn.Conv2d(3,4,3,padding=1)
        self.pool=nn.AdaptiveAvgPool2d((1,1))
        self.fc=nn.Linear(4,nclass)
    def forward(self,x):
        x=torch.relu(self.conv(x))
        return self.fc(self.pool(x).flatten(1))
"""
LESSON=[("md","# Day18 · 评估、保存与加载\n"+NOTE+"\n\n"
"**目标**：model.eval、torch.no_grad、accuracy、torch.save(state_dict)、torch.load(weights_only=True,map_location)。\n\n"
"保存`state_dict`比保存整个模型对象更清晰、兼容性更好；只加载可信文件。`weights_only=True`限制反序列化能力，具体需与PyTorch版本兼容。"),
("code",PRE+"print(torch.__version__,'cuda=',torch.cuda.is_available())"),
("md","## 1. eval与no_grad\n训练时model.train；验证/预测时model.eval并使用no_grad，减少梯度缓存。"),
("code",PRE+CLASS+"""
model=TinyWeather()
X=torch.randn(5,3,32,32); y=torch.tensor([0,1,2,1,0])
model.eval()
with torch.no_grad():
    logits=model(X)
    pred=torch.max(logits,dim=1).indices
correct=(pred==y).sum().item()
accuracy=correct/len(y)
print('logits:',tuple(logits.shape),'correct:',correct,'accuracy:',round(accuracy,3))"""),
("md","## 2. state_dict与文件名兼容\n先做一次小型真实梯度更新，再保存权重字典。任务书中的`test_weather.pth`与`weather.pth`名字不同，本练习同时保存两个同内容文件。"),
("code",PRE+CLASS+"""
torch.manual_seed(18)
model=TinyWeather(); X=torch.randn(4,3,32,32); y=torch.tensor([0,1,2,1])
loss_fn=nn.CrossEntropyLoss(); opt=optim.SGD(model.parameters(),lr=1e-3)
loss=loss_fn(model(X),y); opt.zero_grad(); loss.backward(); opt.step()
os.makedirs('models',exist_ok=True)
state=model.state_dict()
torch.save(state,'models/test_weather.pth')
torch.save(state,'models/weather.pth')
print('saved keys:',list(state.keys())[:3],'loss:',round(loss.item(),4))"""),
("md","## 3. 加载时指定设备并恢复权重\n先重建相同网络结构，再加载权重；state_dict键必须匹配。"),
("code",PRE+CLASS+"""
device=torch.device('cuda' if torch.cuda.is_available() else 'cpu')
restored=TinyWeather().to(device)
weights=torch.load('models/test_weather.pth',map_location=device,weights_only=True)
restored.load_state_dict(weights)
restored.eval()
with torch.no_grad():
    out=restored(torch.zeros(1,3,32,32,device=device))
print('device:',device,'prediction logits:',tuple(out.shape))"""),
("md","## 4. Accuracy计算\n预测类别`argmax(dim=1)`；正确数除以总数。分类输出是logits，不必在argmax前softmax。"),
("code",PRE+CLASS+"""
model=TinyWeather().eval(); X=torch.randn(6,3,32,32); y=torch.tensor([0,1,2,0,1,2])
with torch.no_grad():
    pred=model(X).argmax(dim=1)
acc=(pred==y).float().mean().item()
print('预测:',pred.tolist(),'accuracy:',round(acc,3))""")]
DEMO=[("md","教师提示：删掉权重文件会发生FileNotFoundError；在测试集上训练后再报测试准确率会高估泛化。"),
("code",PRE+CLASS+"""
model=TinyWeather(); path='models/test_weather.pth'
if os.path.exists(path):
    state=torch.load(path,map_location='cpu',weights_only=True)
    model.load_state_dict(state)
    print('安全加载state_dict:',len(state),'个参数张量')
else:
    print('模型权重尚未生成，先执行训练与torch.save单元格')""")]
FILL_FN=[("md","# 03 函数名填空\n"+NOTE+"\n\n补充模式切换、梯度上下文及加载API。"),
("code",PRE+CLASS+"""
model=TinyWeather()
# <1> 切换评估模式
model.⦇eval⦈()
# <2> 关闭自动求导
with torch.⦇no_grad⦈():
    scores=model(torch.zeros(2,3,32,32))
print(scores.shape)"""),
("code","""# <3> 保存参数字典
⦇torch.save⦈(model.state_dict(),'day18_state.pth')
# <4> 仅加载可信权重并映射到CPU
weights=torch.⦇load⦈('day18_state.pth',map_location='cpu',weights_only=True)
model.load_state_dict(weights)
print('loaded')"""),]
FILL_ARG=[("md","# 04 参数填空\n"+NOTE+"\n\n填入文件名、设备映射与weights_only安全选项。"),
("code",PRE+CLASS+"""
model=TinyWeather(); torch.save(model.state_dict(),'tmp18.pth')
# <1> 映射到CPU，启用仅权重加载
map_device=⦃'cpu'⦄
safe_weights=⦃True⦄
weights=torch.load('tmp18.pth',map_location=map_device,
                   weights_only=safe_weights)
model.load_state_dict(weights)
print('keys:',len(weights))"""),
("code","""# <2> 把本轮state_dict保存到官方兼容名字之一
⦃torch.save(model.state_dict(),'test_weather.pth')⦄
# <3> 第二个兼容文件名也需存在
⦃torch.save(model.state_dict(),'weather.pth')⦄
assert os.path.exists('test_weather.pth') and os.path.exists('weather.pth')
print('two checkpoint names saved')"""),]
FILL_CODE=[("md","# 05 完整代码补全\n"+NOTE+"\n\n完整完成验证、保存和加载。"),
("code",PRE+CLASS+"""
model=TinyWeather(); X=torch.randn(3,3,32,32); y=torch.tensor([0,1,2])
model.eval()
# <1> 不计算梯度并取得类别预测
with torch.no_grad():
    ⟦pred=model(X).argmax(dim=1)⟧
accuracy=(pred==y).float().mean().item()
assert 0.0<=accuracy<=1.0
print('accuracy:',accuracy)"""),
("code","""# <2> 保存权重、重建模型并安全加载
os.makedirs('models',exist_ok=True)
⟦torch.save(model.state_dict(),'models/test_weather.pth')⟧
loaded=TinyWeather()
state=⟦torch.load('models/test_weather.pth',map_location='cpu',weights_only=True)⟧
⟦loaded.load_state_dict(state)⟧
print('reload ok:',len(state))"""),]
BUGS=[("md","# 06 错误修复\n"+NOTE+"\n\n修复后验证正确。"),
("md","### 错误1：验证过程没有关闭梯度，仍在训练模式"),("code","""import torch
import torch.nn as nn
m=nn.Linear(3,2)
x=torch.ones(1,3)
y=m(x)
assert not y.requires_grad
print('修复1')"""),
("md","### 错误2：保存了model对象，却按state_dict加载"),("code","""import torch
import torch.nn as nn
m=nn.Linear(3,2)
torch.save(m,'tmp_full_model.pth')
weights=torch.load('tmp_full_model.pth',weights_only=True)
assert isinstance(weights,dict)
print('修复2')"""),
("md","### 错误3：目标路径models目录不存在"),("code","""import torch
m=torch.nn.Linear(2,1)
torch.save(m.state_dict(),'missing_dir/weights.pth')
assert True
print('修复3')"""),
("md","### 错误4：加载时缺少map_location，文件设备与当前设备可能不同"),("code","""import torch
m=torch.nn.Linear(2,1)
torch.save(m.state_dict(),'tmp_state.pth')
w=torch.load('tmp_state.pth',map_location='invalid-device',weights_only=True)
assert isinstance(w,dict)
print('修复4')"""),
("md","### 错误5：恢复权重时网络结构参数不匹配"),("code","""import torch
m1=torch.nn.Linear(3,2);torch.save(m1.state_dict(),'tmp_shape.pth')
m2=torch.nn.Linear(3,4)
m2.load_state_dict(torch.load('tmp_shape.pth',weights_only=True))
assert m2.out_features==2
print('修复5')""")]
FIXED=[("md",""),("code","""import torch
import torch.nn as nn
m=nn.Linear(3,2).eval()
x=torch.ones(1,3)
with torch.no_grad():
    y=m(x)
assert not y.requires_grad
print('修复1')"""),
("md",""),("code","""import torch
import torch.nn as nn
m=nn.Linear(3,2)
torch.save(m.state_dict(),'tmp_full_model.pth')
weights=torch.load('tmp_full_model.pth',map_location='cpu',weights_only=True)
assert isinstance(weights,dict)
print('修复2')"""),
("md",""),("code","""import os,torch
m=torch.nn.Linear(2,1)
os.makedirs('models',exist_ok=True)
torch.save(m.state_dict(),'models/weights.pth')
assert os.path.exists('models/weights.pth')
print('修复3')"""),
("md",""),("code","""import torch
m=torch.nn.Linear(2,1)
torch.save(m.state_dict(),'tmp_state.pth')
w=torch.load('tmp_state.pth',map_location='cpu',weights_only=True)
assert isinstance(w,dict)
print('修复4')"""),
("md",""),("code","""import torch
m1=torch.nn.Linear(3,2);torch.save(m1.state_dict(),'tmp_shape.pth')
m2=torch.nn.Linear(3,2)
m2.load_state_dict(torch.load('tmp_shape.pth',weights_only=True))
assert m2.out_features==2
print('修复5')""")]
PRACTICE=[("md","# 07 独立实训 · 保存并恢复已训练权重\n"+NOTE+"\n\n执行一小步训练，再保存state_dict并重新加载验证输出。"),
("code",PRE+CLASS+"""
model=TinyWeather();X=torch.randn(4,3,32,32);y=torch.tensor([0,1,2,1])
loss_fn=nn.CrossEntropyLoss();opt=optim.SGD(model.parameters(),lr=1e-3)
loss=loss_fn(model(X),y);opt.zero_grad();loss.backward();opt.step()
model.eval()
# <1> 保存state_dict
⟦torch.save(model.state_dict(),'day18_practice.pth')⟧
# <2> weights_only方式加载
state=⟦torch.load('day18_practice.pth',map_location='cpu',weights_only=True)⟧
restored=TinyWeather();⟦restored.load_state_dict(state)⟧"""),
("code","""# <3> 比较同一输入的两模型预测输出
x=torch.randn(2,3,32,32)
with torch.no_grad():
    a=model(x);b=restored(x)
⟦assert torch.allclose(a,b)⟧
print('训练loss:',round(loss.item(),4),'保存/加载输出一致')""")]
TEST=[("md","# 08 限时测试 · Day18（25分钟）\n"+NOTE+"\n\n评估、保存并加载权重，验证状态一致。"),
("code",PRE+CLASS+"""
model=TinyWeather(); x=torch.randn(3,3,32,32); y=torch.tensor([0,1,2])
model.eval()
# <1> 在no_grad中计算类别并准确率
with torch.no_grad():
    pred=⟦model(x).argmax(dim=1)⟧
acc=(pred==y).float().mean().item()
assert 0<=acc<=1"""),
("code","""os.makedirs('models',exist_ok=True)
# <2> 保存checkpoint
⟦torch.save(model.state_dict(),'models/test_weather.pth')⟧
# <3> safe load到CPU并恢复
state=⟦torch.load('models/test_weather.pth',map_location='cpu',weights_only=True)⟧
new_model=TinyWeather()
⟦new_model.load_state_dict(state)⟧
print('accuracy:',round(acc,3),'params:',len(state))""")]
DAY={"id":"day18-pytorch-save-eval","module":"module2","day":18,"title":"PyTorch模型评估、准确率与state_dict保存加载","difficulty":"进阶","minutes":180,"dest":"模块二专项训练/Day18_模型评估与保存",
"lesson":LESSON,"demo_extra":DEMO,"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day18 · 模型评估与保存\n\nmodel.eval/no_grad、accuracy、torch.save(state_dict)、torch.load(weights_only=True,map_location)。课程中的小型CNN做真实随机Tensor梯度更新后生成权重文件；这不代表天气识别性能。\n"}
if __name__=='__main__':
 rel,tea,spec=build_day(DAY);print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
