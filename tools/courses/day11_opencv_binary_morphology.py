"""Day11 OpenCV二值化、形态学与Sobel梯度。合成图像，无外部数据。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day11二值化与形态学。所有图像由NumPy生成。"
PRE = ("import cv2\nimport numpy as np\nimport matplotlib\nmatplotlib.use('Agg')\n"
       "import matplotlib.pyplot as plt\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False")

LESSON = [
("md", "# Day11 · 二值化、形态学与Sobel\n" + NOTE + "\n\n"
 "**目标**：用threshold把灰度图变黑白；用腐蚀/膨胀/开闭运算处理噪点和孔洞；理解Sobel梯度与数据类型。\n\n"
 "约定：前景白(255)、背景黑(0)。`THRESH_BINARY_INV`会反转阈值两侧。形态学结构元素可用`getStructuringElement`创建。"),
("code", PRE + "\nprint('OpenCV', cv2.__version__)"),
("md", "## 1. threshold：固定阈值与反二值化\n返回`ret, dst`；当输入值大于阈值时，普通二值化置maxval，否则置0；INV相反。"),
("code", """gray = np.zeros((100, 160), dtype=np.uint8)
gray[25:75, 35:125] = 200
gray[45:55, 75:85] = 80
ret, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
ret2, inv = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
print('阈值:', ret, '普通结果像素:', int(binary[30, 40]), int(binary[5, 5]))
print('反二值结果像素:', int(inv[30, 40]), int(inv[5, 5]))
fig, ax = plt.subplots(1, 3, figsize=(9, 3))
for a, im, title in zip(ax, [gray, binary, inv], ['灰度', 'BINARY', 'BINARY_INV']):
    a.imshow(im, cmap='gray', vmin=0, vmax=255); a.set_title(title); a.axis('off')
plt.show()"""),
("md", "## 2. OTSU自动阈值（拓展）\n数据灰度分成前景/背景两群时，`THRESH_OTSU`自动寻找阈值；常与`THRESH_BINARY`按位或组合。"),
("code", """ret_otsu, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
print('自动阈值:', ret_otsu, '输出唯一值:', np.unique(otsu).tolist())"""),
("md", "## 3. 结构元素、腐蚀与膨胀\n腐蚀缩小白色前景；膨胀扩大白色前景。卷积核尺寸和形状会影响效果。"),
("code", """noisy = np.zeros((100, 140), dtype=np.uint8)
noisy[30:70, 45:95] = 255
noisy[20, 20] = 255; noisy[80, 110] = 255
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
eroded = cv2.erode(noisy, kernel, iterations=1)
dilated = cv2.dilate(noisy, kernel, iterations=1)
print('核shape:', kernel.shape, '原白像素:', int(np.count_nonzero(noisy)))
print('腐蚀后:', int(np.count_nonzero(eroded)), '膨胀后:', int(np.count_nonzero(dilated)))"""),
("md", "## 4. 开运算与闭运算\n开运算=先腐蚀再膨胀，常用于去除小白噪点；闭运算=先膨胀再腐蚀，常用于填小黑孔。"
 "Top-hat=原图减开运算结果，可突出小亮目标。Black-hat=闭运算结果减原图，可突出小暗目标。"),
("code", """opened = cv2.morphologyEx(noisy, cv2.MORPH_OPEN, kernel)
closed = cv2.morphologyEx(noisy, cv2.MORPH_CLOSE, kernel)
tophat = cv2.morphologyEx(noisy, cv2.MORPH_TOPHAT, kernel)
blackhat = cv2.morphologyEx(noisy, cv2.MORPH_BLACKHAT, kernel)
print('开/闭/Tophat/Blackhat shapes:', opened.shape, closed.shape, tophat.shape, blackhat.shape)
fig, ax = plt.subplots(1, 4, figsize=(10, 3))
for a, im, title in zip(ax, [opened, closed, tophat, blackhat], ['OPEN', 'CLOSE', 'TOPHAT', 'BLACKHAT']):
    a.imshow(im, cmap='gray', vmin=0, vmax=255); a.set_title(title); a.axis('off')
plt.show()"""),
("md", "## 5. Sobel与Scharr\nSobel的`dx,dy`指定求导方向；`CV_32F`保留正负梯度。`ksize=-1`使用Scharr算子（不是普通Sobel核尺寸）。"
 "显示梯度幅值时先取绝对值，再转成`uint8`。"),
("code", """sx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
sy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
scharr_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=-1)
edge = cv2.convertScaleAbs(sx)
print('Sobel dtype:', sx.dtype, 'Scharr shape:', scharr_x.shape, '边缘图:', edge.shape)
plt.imshow(edge, cmap='gray'); plt.title('Sobel X方向梯度'); plt.axis('off'); plt.show()"""),
("md", "## 竞赛常用代码\n"
 "```python\nret, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)\n"
 "kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))\n"
 "top = cv2.morphologyEx(binary, cv2.MORPH_TOPHAT, kernel)\n"
 "sx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=-1)  # Scharr\n"
 "closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)\n```\n"),
]

DEMO = [("md", "教师演示建议：同一张二值图逐步加入孤立白点和小黑洞，让学生预测OPEN/CLOSE的作用。演示梯度为何使用CV_32F。"),
("code", """# 【教师演示】阈值 -> 去噪 -> 闭合断裂 -> 计算Scharr梯度
scene = np.zeros((120, 180), dtype=np.uint8)
cv2.rectangle(scene, (30, 35), (140, 85), 210, -1)
scene[58:62, 75:95] = 0
scene[15, 15] = 255; scene[100, 155] = 255
_, bw = cv2.threshold(scene, 127, 255, cv2.THRESH_BINARY)
k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
clean = cv2.morphologyEx(bw, cv2.MORPH_OPEN, k)
joined = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, k)
grad = cv2.Sobel(scene, cv2.CV_32F, 1, 0, ksize=-1)
fig, axes = plt.subplots(1, 4, figsize=(10, 3))
for ax, im, title in zip(axes, [scene, bw, joined, cv2.convertScaleAbs(grad)], ['原图', '阈值', 'OPEN+CLOSE', 'Scharr X']):
    ax.imshow(im, cmap='gray'); ax.set_title(title); ax.axis('off')
plt.show()
print('结果像素:', np.unique(joined).tolist(), '梯度类型:', grad.dtype)""")]

FILL_FN = [
("md", "# 03 函数名填空\n" + NOTE + "\n\n只填写函数名/属性名。"),
("code", PRE + """
gray = np.zeros((50, 70), dtype=np.uint8); gray[10:40, 20:50] = 200
# <1> 固定阈值二值化
ret, bw = cv2.⦇threshold⦈(gray, 127, 255, cv2.THRESH_BINARY_INV)
print('前景像素:', int(np.count_nonzero(bw)))"""),
("code", """kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
# <2> 开运算去小白噪点
opened = cv2.⦇morphologyEx⦈(bw, cv2.MORPH_OPEN, kernel)
# <3> 腐蚀缩小白色前景
shrunk = cv2.⦇erode⦈(bw, kernel)
print(opened.shape, shrunk.shape)"""),
("code", """# <4> 计算X方向Scharr梯度（Sobel API，ksize=-1）
gx = cv2.⦇Sobel⦈(gray, cv2.CV_32F, 1, 0, ksize=-1)
assert gx.dtype == np.float32
# <5> 把float梯度绝对值转uint8便于显示
vis = cv2.⦇convertScaleAbs⦈(gx)
print(vis.dtype, vis.shape)"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n填写参数值；注意形态学操作码与方向。"),
("code", PRE + """
gray = np.zeros((60, 80), dtype=np.uint8); gray[15:45, 20:60] = 200
# <1> 阈值127、最大值255、反二值化（填写最后一个参数）
_, inv = cv2.threshold(gray, 127, 255, ⦃cv2.THRESH_BINARY_INV⦄)
assert set(np.unique(inv)) <= {0, 255}
print(np.unique(inv).tolist())"""),
("code", """kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
# <2> Top-hat操作码（填写operation参数）
top = cv2.morphologyEx(inv, ⦃cv2.MORPH_TOPHAT⦄, kernel)
# <3> 闭运算操作码
closed = cv2.morphologyEx(inv, ⦃cv2.MORPH_CLOSE⦄, kernel)
print(top.shape, closed.shape)"""),
("code", """# <4> Sobel的x方向一阶导数、y方向零阶、Scharr ksize=-1
dx = ⦃1⦄
dy = ⦃0⦄
k = ⦃-1⦄
sx = cv2.Sobel(gray, cv2.CV_32F, dx, dy, ksize=k)
assert sx.dtype == np.float32
print('梯度范围:', float(sx.min()), float(sx.max()))"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n每个空补全完整表达式。"),
("code", PRE + """
gray = np.zeros((80, 100), dtype=np.uint8)
gray[20:60, 25:75] = 220
# <1> 反二值化阈值，ret和输出图分别接收返回值
⟦ret, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)⟧
assert binary.shape == gray.shape"""),
("code", """kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
# <2> 使用Top-hat操作提取亮小目标
⟦top = cv2.morphologyEx(binary, cv2.MORPH_TOPHAT, kernel)⟧
# <3> 使用闭运算填补小黑孔
⟦closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)⟧
print(top.shape, closed.shape)"""),
("code", """# <4> 计算X方向Scharr梯度
⟦gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=-1)⟧
# <5> 绝对值转换为可显示的8位图像
⟦edge = cv2.convertScaleAbs(gx)⟧
assert edge.dtype == np.uint8
plt.imshow(edge, cmap='gray'); plt.axis('off'); plt.show()"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n每个错误代码都必须真实报错；修复版本必须通过assert。"),
("md", "### 错误1：threshold返回两个值，却只接收一个"),
("code", """import cv2
import numpy as np
gray = np.zeros((20, 20), dtype=np.uint8)
binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
assert binary.shape == gray.shape
print('错误1已修复')"""),
("md", "### 错误2：腐蚀函数的结构元素kernel未定义"),
("code", """import cv2
import numpy as np
bw = np.zeros((20, 20), dtype=np.uint8)
result = cv2.erode(bw, kernel)
assert result.shape == bw.shape
print('错误2已修复')"""),
("md", "### 错误3：形态学操作类型传入不存在的常量"),
("code", """import cv2
import numpy as np
bw = np.zeros((20, 20), dtype=np.uint8)
k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
result = cv2.morphologyEx(bw, cv2.MORPH_CLOSEE, k)
assert result.shape == bw.shape
print('错误3已修复')"""),
("md", "### 错误4：Sobel核尺寸ksize必须为正奇数（或用-1表示Scharr）"),
("code", """import cv2
import numpy as np
gray = np.tile(np.arange(20, dtype=np.uint8), (20, 1))
gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=2)
assert np.count_nonzero(gx) > 0
print('错误4已修复')"""),
("md", "### 错误5：Scharr ksize=-1却将导数方向dx/dy都设为0"),
("code", """import cv2
import numpy as np
gray = np.tile(np.arange(20, dtype=np.uint8), (20, 1))
gx = cv2.Sobel(gray, cv2.CV_32F, 0, 0, ksize=-1)
assert np.count_nonzero(gx) > 0
print('错误5已修复')"""),
]
FIXED = [
("md", ""),
("code", """import cv2
import numpy as np
gray = np.zeros((20, 20), dtype=np.uint8)
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
assert binary.shape == gray.shape
print('错误1已修复')"""),
("md", ""),
("code", """import cv2
import numpy as np
bw = np.zeros((20, 20), dtype=np.uint8)
k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
result = cv2.erode(bw, k)
assert result.shape == bw.shape
print('错误2已修复')"""),
("md", ""),
("code", """import cv2
import numpy as np
bw = np.zeros((20, 20), dtype=np.uint8)
k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
result = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, k)
assert result.shape == bw.shape
print('错误3已修复')"""),
("md", ""),
("code", """import cv2
import numpy as np
gray = np.tile(np.arange(20, dtype=np.uint8), (20, 1))
gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
vis = cv2.convertScaleAbs(gx)
assert np.count_nonzero(vis) > 0 and vis.dtype == np.uint8
print('错误4已修复')"""),
("md", ""),
("code", """import cv2
import numpy as np
gray = np.tile(np.arange(20, dtype=np.uint8), (20, 1))
gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=-1)
assert np.count_nonzero(gx) > 0
print('错误5已修复')"""),
]

PRACTICE = [("md", "# 07 独立实训 · 二值图像清理与边缘\n" + NOTE + "\n\n"
 "处理合成字符图：反向阈值、开运算去噪、闭运算填断口、Scharr计算梯度。"),
("code", PRE + """
img = np.zeros((100, 140), dtype=np.uint8)
cv2.rectangle(img, (25, 25), (110, 75), 210, -1)
img[45:50, 55:80] = 0
img[15, 15] = 255
# <1> 反向二值化
_, binary = ⟦cv2.threshold(img, 127, 255, cv2.THRESH_BINARY_INV)⟧
assert set(np.unique(binary)) <= {0, 255}"""),
("code", """kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
# <2> 开运算去除孤立噪点
opened = ⟦cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)⟧
# <3> 闭运算连接前景并填小黑孔
closed = ⟦cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)⟧
print('处理前后白像素:', np.count_nonzero(binary), np.count_nonzero(closed))"""),
("code", """# <4> 计算X方向Scharr梯度
sx = ⟦cv2.Sobel(img, cv2.CV_32F, 1, 0, ksize=-1)⟧
# <5> 转成可视化的绝对梯度图
edge = ⟦cv2.convertScaleAbs(sx)⟧
# <6> 显示原图、清理结果、梯度结果
fig, ax = plt.subplots(1, 3, figsize=(8, 3))
for a, data, title in zip(ax, [img, closed, edge], ['原图', '开闭运算', 'Scharr X']):
    a.imshow(data, cmap='gray'); a.set_title(title); a.axis('off')
plt.show()
print('实训完成')"""),
]
TEST = [("md", "# 08 限时测试 · Day11（30分钟）\n" + NOTE + "\n\n补全代码并通过shape、类型和像素值断言。"),
("code", PRE + """
gray = np.zeros((64, 80), dtype=np.uint8)
gray[16:48, 20:60] = 200
# <1> 用BINARY_INV阈值化，阈值127，最大值255
_, inv = ⟦cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)⟧
assert inv.shape == gray.shape and set(np.unique(inv)) <= {0, 255}"""),
("code", """# <2> 创建3x3矩形kernel
kernel = ⟦cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))⟧
# <3> 做闭运算
closed = ⟦cv2.morphologyEx(inv, cv2.MORPH_CLOSE, kernel)⟧
assert closed.shape == inv.shape"""),
("code", """# <4> 计算Y方向Sobel梯度，float32，dx=0、dy=1、ksize=3
sy = ⟦cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)⟧
assert sy.dtype == np.float32
# <5> 转为uint8梯度图
edge = ⟦cv2.convertScaleAbs(sy)⟧
assert edge.dtype == np.uint8
print('Day11测试完成:', closed.shape, edge.shape)"""),]

DAY = {"id":"day11-opencv-morphology", "module":"module3", "day":11,
       "title":"OpenCV二值化、形态学操作与Sobel梯度", "difficulty":"进阶", "minutes":210,
       "dest":"模块三专项训练/Day11_二值化与形态学", "lesson":LESSON,"demo_extra":DEMO,
       "exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},
       "bugfix":(BUGS,FIXED), "practice":PRACTICE,"test":TEST,
       "readme":"# Day11 · 二值化与形态学\n\n固定阈值与OTSU、BINARY_INV、结构元素、腐蚀膨胀、开闭运算、Top-hat/Black-hat、Sobel与Scharr。所有输入图像均为代码合成。\n"}

if __name__ == "__main__":
    rel, tea, spec=build_day(DAY)
    print("built:",rel,"gates:",[(g['student'],g['blanks']) for g in spec['pairs']])
