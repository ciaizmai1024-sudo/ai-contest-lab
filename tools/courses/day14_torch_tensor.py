"""Day14 PyTorch Tensor基础：shape、索引、变形与设备。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day14 PyTorch Tensor。所有例子CPU可运行。"
PRE = "import torch\nimport numpy as np\n"
LESSON = [
("md", "# Day14 · PyTorch Tensor基础\n" + NOTE + "\n\n"
 "**目标**：会创建Tensor、读shape/dtype、索引切片、reshape/view、增加batch维、求最大值与类别索引、选择CPU/GPU设备。\n\n"
 "NumPy数组和Tensor都保存多维数值；Tensor支持自动微分和GPU计算。数据和模型必须放在同一个device。"),
("code", PRE + "print('torch:', torch.__version__); print('CUDA available:', torch.cuda.is_available())"),
("md", "## 1. 创建Tensor与类型\n`torch.tensor()`从列表构造；`zeros/ones/randn`创建常用张量。图片输入常转成float。"),
("code", """a = torch.tensor([[1, 2], [3, 4]])
z = torch.zeros((2, 3))
o = torch.ones((2, 2), dtype=torch.float32)
r = torch.randn(2, 2)
print(a, a.shape, a.dtype, a.ndim)
print('zeros:', z.shape, 'ones dtype:', o.dtype, 'random:', r.shape)"""),
("md", "## 2. 索引与切片\n索引规则和NumPy一致；分类模型输出通常`(batch, 类别数)`。"),
("code", """x = torch.tensor([[10, 11, 12], [20, 21, 22]])
print(x[1, 2].item(), x[:, 1].tolist())"""),
("md", "## 3. view/reshape与batch维\n`reshape`改变形状但元素总数不变；`unsqueeze(0)`在最前面增加batch维，单张图片变成一批。"),
("code", """x = torch.arange(12)
m = x.reshape(3, 4)
image = torch.zeros((3, 32, 32))
batch = image.unsqueeze(0)
print('矩阵:', m.shape, '单图:', image.shape, '加batch:', batch.shape)
print('去掉batch:', batch.squeeze(0).shape)"""),
("md", "## 4. 最大值与预测类别\n`torch.max(x, dim=1)`同时返回每行最大值和下标；`argmax`只取下标。下标可作为类别编号。"),
("code", """logits = torch.tensor([[0.2, 1.5, -0.1], [2.0, 0.3, 0.1]])
values, indices = torch.max(logits, dim=1)
print(values.tolist(), indices.tolist(), torch.argmax(logits, dim=1).tolist())"""),
("md", "## 5. NumPy转换与设备\n`torch.from_numpy()`可共享CPU内存；`.numpy()`要求Tensor在CPU且不需要梯度。GPU存在时再迁移到cuda。"),
("code", """arr = np.array([1, 2, 3], dtype=np.float32)
t = torch.from_numpy(arr)
back = t.numpy()
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
t_device = t.to(device)
print(t.shape, t.dtype, back.tolist(), device, t_device.device)"""),
]
DEMO = [("md", "教师演示：把3张图片stack成batch，讲输入从(CHW)到(BCHW)；比较max(dim=1)返回值和argmax索引。"),
("code", """images = torch.arange(3*2*2*2, dtype=torch.float32).reshape(3, 2, 2, 2)
print('batch图片:', images.shape)
logits = torch.tensor([[0.1, 0.9], [0.8, 0.2], [0.5, 0.6]])
conf, pred = torch.max(logits, dim=1)
print('类别编号:', pred.tolist(), '置信分数:', conf.tolist())""")]
FILL_FN = [("md", "# 03 函数名填空\n"+NOTE+"\n\n只填函数名/属性名。"),
("code", PRE+"""
x = torch.⦇tensor⦈([[1, 2], [3, 4]])
print(x.shape, x.dtype)"""),
("code", """x = torch.arange(6)
# <2> 改成2行3列
m = x.⦇reshape⦈(2, 3)
# <3> 在最前面增加batch维
b = m.⦇unsqueeze⦈(0)
print(m.shape, b.shape)"""),
("code", """scores = torch.tensor([[0.1, 0.8, 0.2]])
# <4> 取每行最大值的类别下标
pred = torch.⦇argmax⦈(scores, dim=1)
print(pred.tolist())"""),]
FILL_ARG = [("md", "# 04 参数填空\n"+NOTE+"\n\n填入维度、形状或设备条件。"),
("code", PRE+"""
x = torch.arange(24)
# <1> reshape成2×3×4
v = x.reshape(⦃2, 3, 4⦄)
print(v.shape)"""),
("code", """scores = torch.tensor([[0.3, 0.7], [0.9, 0.1]])
# <2> 沿类别维(第1维)取最大类别
pred = torch.argmax(scores, dim=⦃1⦄)
# <3> 单图CHW张量增加第0维作为batch
image = torch.zeros((3, 32, 32))
batch = image.unsqueeze(⦃0⦄)
print(pred.tolist(), batch.shape)"""),
("code", """device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
x = torch.ones((2, 2))
# <4> 把Tensor放到当前设备
x = x.to(⦃device⦄)
# <5> zeros创建指定形状
z = torch.zeros(⦃(2, 3)⦄)
print(x.device, z.shape)"""),]
FILL_CODE = [("md", "# 05 完整代码补全\n"+NOTE+"\n\n补全完整表达式。"),
("code", PRE+"""
# <1> 创建3张单通道28×28图像组成的batch
images = ⟦torch.zeros((3, 1, 28, 28))⟧
assert images.shape == (3, 1, 28, 28)
# <2> 展平每张图像，输出(batch, features)
flat = ⟦images.reshape(images.shape[0], -1)⟧
print(flat.shape)"""),
("code", """logits = torch.tensor([[0.1, 0.8, 0.2], [0.9, 0.05, 0.05]])
# <3> 每个样本预测分数最大的类别编号
pred = ⟦torch.argmax(logits, dim=1)⟧
assert pred.tolist() == [1, 0]
# <4> 创建设备并迁移数据
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
⟦logits = logits.to(device)⟧
print(pred.tolist(), logits.device)"""),]
BUGS=[("md","# 06 错误修复\n"+NOTE+"\n\n每格修改一个真实错误，并通过断言。"),
("md","### 错误1：reshape的元素总数对不上"),("code","""import torch
x = torch.arange(10)
y = x.reshape(2, 5)
assert y.shape == (3, 3)
print('修复1')"""),
("md","### 错误2：索引越界"),("code","""import torch
x = torch.tensor([4, 5, 6])
value = x[3]
assert value.item() == 6
print('修复2')"""),
("md","### 错误3：max维度错误，按特征而不是类别取最大"),("code","""import torch
scores = torch.tensor([[0.1, 0.9, 0.2]])
pred = torch.argmax(scores, dim=0)
assert pred.shape == (1,) and pred.item() == 1
print('修复3')"""),
("md","### 错误4：unsqueeze后维度位置不符合batch-first"),("code","""import torch
image = torch.zeros((3, 32, 32))
batch = image.unsqueeze(1)
assert batch.shape == (1, 3, 32, 32)
print('修复4')"""),
("md","### 错误5：CPU张量与CUDA device条件混淆"),("code","""import torch
device = torch.device('cuda')
x = torch.ones(2).to(device)
assert x.device.type == 'cpu'
print('修复5')""")]
FIXED=[("md",""),("code","""import torch
x = torch.arange(10)
y = x.reshape(2, 5)
assert y.shape == (2, 5)
print('修复1')"""),("md",""),("code","""import torch
x = torch.tensor([4, 5, 6])
value = x[2]
assert value.item() == 6
print('修复2')"""),("md",""),("code","""import torch
scores = torch.tensor([[0.1, 0.9, 0.2]])
pred = torch.argmax(scores, dim=1)
assert pred.shape == (1,) and pred.item() == 1
print('修复3')"""),("md",""),("code","""import torch
image = torch.zeros((3, 32, 32))
batch = image.unsqueeze(0)
assert batch.shape == (1, 3, 32, 32)
print('修复4')"""),("md",""),("code","""import torch
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
x = torch.ones(2).to(device)
assert x.device == device
print('修复5')""")]
PRACTICE=[("md","# 07 独立实训 · 图片batch与分类结果\n"+NOTE+"\n\n补齐小Tensor流程，所有维度断言通过。"),
("code",PRE+"""
# <1> 构造4个样本、3个特征的float Tensor
x = ⟦torch.randn(4, 3)⟧
assert x.shape == (4, 3)
# <2> 对每个样本预测3类分数，取得类别下标
logits = torch.tensor([[0.1,0.8,0.1],[0.7,0.2,0.1],[0.2,0.3,0.5],[0.6,0.1,0.3]])
pred = ⟦torch.argmax(logits, dim=1)⟧
print(pred.tolist())"""),
("code","""# <3> 类别下标是4个预测结果
assert pred.shape == ⟦(4,)⟧
# <4> 转为二维图片batch，并把其放到可用设备
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
images = torch.zeros((4, 1, 28, 28))
images = ⟦images.to(device)⟧
assert images.shape == (4, 1, 28, 28)
print('device:', images.device, 'shape:', images.shape)""")]
TEST=[("md","# 08 限时测试 · Day14（20分钟）\n"+NOTE+"\n\n自行补齐Tensor创建、reshape、预测和设备迁移。"),
("code",PRE+"""
# <1> 创建12个连续整数，reshape成3×4
x = ⟦torch.arange(12).reshape(3, 4)⟧
assert x.shape == (3, 4)
# <2> 增加batch维得到1×3×4
b = ⟦x.unsqueeze(0)⟧
assert b.shape == (1, 3, 4)"""),
("code","""scores = torch.tensor([[0.2, 0.7, 0.1], [0.8, 0.1, 0.1]])
# <3> 取两个样本预测类别
pred = ⟦torch.argmax(scores, dim=1)⟧
assert pred.tolist() == [1, 0]
# <4> 计算每行最大分数
values = ⟦torch.max(scores, dim=1).values⟧
assert values.shape == (2,)
print('预测:', pred.tolist(), '分数:', values.tolist())""")]
DAY={"id":"day14-pytorch-tensor","module":"module2","day":14,"title":"PyTorch Tensor创建、维度、索引与设备迁移","difficulty":"基础","minutes":180,
"dest":"模块二专项训练/Day14_Tensor基础","lesson":LESSON,"demo_extra":DEMO,
"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},
"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day14 · PyTorch Tensor基础\n\nTensor创建、shape/dtype、索引切片、reshape/view、unsqueeze/squeeze、argmax/max与device迁移。所有示例CPU可跑，CUDA自动可选。\n"}
if __name__=='__main__':
 rel,tea,spec=build_day(DAY); print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
