"""Day10 OpenCV 图像与 NumPy 基础（校内教学复刻，不是官方资源）。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day10 OpenCV图像基础。图像均由代码合成，不含个人信息。"
PRE = ("import cv2\nimport numpy as np\nimport matplotlib\nmatplotlib.use('Agg')\n"
       "import matplotlib.pyplot as plt\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False")

LESSON = [
("md", "# Day10 · OpenCV 图像基础\n" + NOTE + "\n\n"
 "**目标**：把图像当作NumPy数组；正确读写、看shape/dtype、理解BGR/RGB；会缩放、切片ROI并用Matplotlib显示。\n\n"
 "**先记住**：`img.shape` 是 `(H, W, C)`，即高、宽、通道数；`cv2.resize(img, (W, H))` 参数顺序是宽、高；"
 "OpenCV彩色图默认BGR，Matplotlib按RGB显示。图片通常是 `uint8`，像素范围0~255。\n\n"
 "本课程使用程序生成的几何图形作练习数据。`cv2.imshow()` 需要桌面GUI，Notebook环境统一用Matplotlib。"),
("code", PRE + "\nprint('OpenCV', cv2.__version__)"),
("md", "## 1. 图像就是数组：通道、类型和坐标\n坐标访问顺序是 `[行, 列]`，也就是 `[y, x]`；彩色图再加通道下标。"),
("code", """# 生成一张 120高×160宽 的合成 BGR 图片（背景黑、红色方块）
bgr = np.zeros((120, 160, 3), dtype=np.uint8)
bgr[20:70, 30:90] = (0, 0, 255)       # BGR: 蓝、绿、红
print('shape:', bgr.shape)
print('dtype:', bgr.dtype)
print('左上像素(BGR):', bgr[0, 0].tolist())
print('方块像素(BGR):', bgr[30, 40].tolist())"""),
("md", "## 2. imread / imwrite：读入和保存\n`cv2.imread(path)` 读不到文件会返回 `None`，要先判断。"
 "合成图先保存为PNG，再读回来；`imwrite` 的返回值表示是否写入成功。"),
("code", """ok = cv2.imwrite('day10_scene.png', bgr)
img = cv2.imread('day10_scene.png')
assert ok and img is not None
print('写入成功:', ok)
print('读入shape:', img.shape, '类型:', img.dtype)"""),
("md", "## 3. BGR 转 RGB，再交给 Matplotlib\nOpenCV读入的BGR不能直接当RGB显示，否则红蓝会互换。"),
("code", """rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
fig, axes = plt.subplots(1, 2, figsize=(7, 3))
axes[0].imshow(img)
axes[0].set_title('直接显示BGR（红蓝颠倒）')
axes[1].imshow(rgb)
axes[1].set_title('转换RGB后（颜色正确）')
for ax in axes:
    ax.axis('off')
fig.tight_layout()
plt.show()
print('RGB方块像素:', rgb[30, 40].tolist())"""),
("md", "## 4. resize：参数是(宽, 高)\n原图shape写`(高, 宽, 通道)`；缩放目标写`(宽, 高)`，顺序相反。"),
("code", """small = cv2.resize(img, (80, 60))
print('缩放后shape:', small.shape)   # (60, 80, 3)"""),
("md", "## 5. 切片与ROI\nROI写法 `img[y1:y2, x1:x2]`，即先行(高)范围，再列(宽)范围；切片右端不包含。"),
("code", """roi = img[20:70, 30:90]
print('ROI shape:', roi.shape)
plt.imshow(cv2.cvtColor(roi, cv2.COLOR_BGR2RGB))
plt.title('提取出的彩色ROI')
plt.axis('off')
plt.show()"""),
("md", "## 6. 灰度图\n灰度图只有二维 `(H, W)`；彩色图通常是三维 `(H, W, 3)`。灰度转换由OpenCV按颜色权重计算。"),
("code", """gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
print('灰度shape:', gray.shape, 'dtype:', gray.dtype)
plt.imshow(gray, cmap='gray', vmin=0, vmax=255)
plt.title('灰度图')
plt.axis('off')
plt.show()"""),
("md", "## 竞赛容易错的四点\n"
 "1. `shape` 是高、宽、通道；2. `resize` 参数是宽、高；3. OpenCV是BGR，Matplotlib是RGB；"
 "4. ROI切片先y后x，右边界不包含。\n\n检查读图失败：`img is None`；查看类型：`img.dtype`；取红色通道（RGB图）：`rgb[:, :, 0]`。"),
]

DEMO = [
("md", "教师演示建议：先让学生预测红色方块在BGR和RGB下的像素值，再运行。然后把resize的(宽,高)故意写反，观察shape。"),
("code", """# 对比 RGB 图中的通道切片：第0通道是红色强度
red_channel = rgb[:, :, 0]
print('红色通道shape:', red_channel.shape)
print('红色方块位置的R值:', int(red_channel[30, 40]))
print('其他位置的R值:', int(red_channel[5, 5]))
# ROI坐标框到原图上验证
marked = img.copy()
cv2.rectangle(marked, (30, 20), (89, 69), (0, 255, 0), 2)
plt.imshow(cv2.cvtColor(marked, cv2.COLOR_BGR2RGB))
plt.title('绿色框标记ROI边界')
plt.axis('off')
plt.show()"""),
]

FILL_FN = [
("md", "# 03 函数名填空\n" + NOTE + "\n\n只填函数名/属性名；先运行准备代码。"),
("code", PRE + """
bgr = np.zeros((100, 140, 3), dtype=np.uint8)
bgr[10:50, 20:60] = (0, 0, 255)
# <1> 把BGR转换为灰度图
gray = cv2.⦇cvtColor⦈(bgr, cv2.COLOR_BGR2GRAY)
assert gray.shape == (100, 140)
print('灰度shape:', gray.shape)"""),
("code", """# <2> 把BGR转为RGB后显示（填写颜色转换函数）
rgb = cv2.⦇cvtColor⦈(bgr, cv2.COLOR_BGR2RGB)
plt.imshow(rgb)
plt.axis('off')
plt.show()
# <3> 把图缩放到宽70、高50
small = cv2.⦇resize⦈(bgr, (70, 50))
print('缩放shape:', small.shape)"""),
("code", """# <4> 用OpenCV写图到磁盘（函数名）
ok = cv2.⦇imwrite⦈('day10_fn.png', bgr)
assert ok
# <5> 再读入彩色图（函数名）
loaded = cv2.⦇imread⦈('day10_fn.png')
assert loaded is not None
print('读取shape:', loaded.shape)"""),
]

FILL_ARG = [
("md", "# 04 参数填空\n" + NOTE + "\n\n函数名已给出，只填空缺参数或取值。"),
("code", PRE + """
bgr = np.zeros((90, 120, 3), dtype=np.uint8)
bgr[10:40, 15:45] = (0, 0, 255)
# <1> 灰度转换码（填写常量）
gray = cv2.cvtColor(bgr, ⦃cv2.COLOR_BGR2GRAY⦄)
assert gray.shape == (90, 120)
print(gray.shape)"""),
("code", """# <2> resize目标宽60、高45。注意参数顺序是(宽, 高)
small = cv2.resize(bgr, ⦃(60, 45)⦄)
assert small.shape == (45, 60, 3)
print('缩放shape:', small.shape)
# <3> 取图像 y=10:40, x=15:45 的ROI
roi = bgr[⦃10:40, 15:45⦄]
assert roi.shape == (30, 30, 3)
print('ROI shape:', roi.shape)"""),
("code", """# <4> 读取颜色通道数（填写通道维度下标）
print('通道数:', bgr.shape[⦃2⦄])
# <5> 把BGR图转换到RGB（填写颜色转换码）
rgb = cv2.cvtColor(bgr, ⦃cv2.COLOR_BGR2RGB⦄)
assert rgb[20, 20].tolist() == [255, 0, 0]
print('RGB红色像素:', rgb[20, 20].tolist())"""),
]

FILL_CODE = [
("md", "# 05 完整代码补全\n" + NOTE + "\n\n每空补一条完整语句。"),
("code", PRE + """
# 构造 80高、100宽的黑色BGR图像
img = np.zeros((80, 100, 3), dtype=np.uint8)
# <1> 在 y=15:55、x=20:70 画出红色块（BGR）
⟦img[15:55, 20:70] = (0, 0, 255)⟧
# <2> 转为RGB给Matplotlib显示
⟦rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)⟧
plt.imshow(rgb)
plt.axis('off')
plt.show()"""),
("code", """# <3> 从图像取出同一区域ROI
⟦roi = img[15:55, 20:70]⟧
assert roi.shape == (40, 50, 3)
# <4> 缩放到宽25、高20
⟦tiny = cv2.resize(roi, (25, 20))⟧
assert tiny.shape == (20, 25, 3)
print('ROI:', roi.shape, '缩放:', tiny.shape)"""),
("code", """# <5> 灰度化，并检查灰度图是二维
⟦gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)⟧
assert gray.ndim == 2
print('所有检查通过:', gray.shape, gray.dtype)"""),
]

BUGS = [
("md", "# 06 错误修复\n" + NOTE + "\n\n每个错误单元必须先真实报错；修复版必须运行并通过断言。"),
("md", "### 错误1：把路径拼错，imread返回None后仍访问shape"),
("code", """import cv2
import numpy as np
img = cv2.imread('definitely_missing_day10.png')
print(img.shape)
print('错误1已修复')"""),
("md", "### 错误2：把resize参数写成(高,宽)，宽高与目标要求相反"),
("code", """import cv2
import numpy as np
img = np.zeros((40, 80, 3), dtype=np.uint8)
small = cv2.resize(img, (20, 10))
assert small.shape == (20, 10, 3)       # 目标其实是宽20、高10，正确shape应(10,20,3)
print('错误2已修复')"""),
("md", "### 错误3：把二维灰度图当彩色三通道图访问"),
("code", """import cv2
import numpy as np
gray = np.zeros((30, 50), dtype=np.uint8)
channel = gray[:, :, 0]
assert channel.shape == (30, 50)
print('错误3已修复')"""),
("md", "### 错误4：灰度转换后仍当作三通道RGB图（输出维度错误）"),
("code", """import cv2
import numpy as np
bgr = np.zeros((2, 2, 3), dtype=np.uint8)
bgr[:] = (0, 0, 255)
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
assert rgb.ndim == 3 and rgb.shape[2] == 3
print('错误4已修复')"""),
("md", "### 错误5：ROI把x/y顺序写反（期望宽20、高10）"),
("code", """import numpy as np
img = np.zeros((40, 60, 3), dtype=np.uint8)
roi = img[5:25, 10:20]
assert roi.shape[:2] == (10, 20)
print('错误5已修复')"""),
]

FIXED = [
("md", ""),
("code", """import cv2
import numpy as np
img = np.zeros((20, 30, 3), dtype=np.uint8)   # 使用存在的合成图像
assert img is not None and img.shape == (20, 30, 3)
print('错误1已修复')"""),
("md", ""),
("code", """import cv2
import numpy as np
img = np.zeros((40, 80, 3), dtype=np.uint8)
small = cv2.resize(img, (20, 10))
assert small.shape == (10, 20, 3)
print('错误2已修复')"""),
("md", ""),
("code", """import cv2
import numpy as np
gray = np.zeros((30, 50), dtype=np.uint8)
assert gray.ndim == 2 and gray.shape == (30, 50)
channel = gray[:, :]
assert channel.shape == (30, 50)
print('错误3已修复')"""),
("md", ""),
("code", """import cv2
import numpy as np
bgr = np.zeros((2, 2, 3), dtype=np.uint8)
bgr[:] = (0, 0, 255)
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
assert rgb.ndim == 3 and rgb.shape[2] == 3
assert rgb[0, 0].tolist() == [255, 0, 0]
print('错误4已修复')"""),
("md", ""),
("code", """import numpy as np
img = np.zeros((40, 60, 3), dtype=np.uint8)
roi = img[5:15, 10:30]    # y范围10高，x范围20宽
assert roi.shape[:2] == (10, 20)
print('错误5已修复')"""),
]

PRACTICE = [
("md", "# 07 独立实训 · 合成证件图像预处理\n" + NOTE + "\n\n"
 "生成一张包含两种颜色块的合成图；完成读写、RGB转换、ROI和缩放。所有assert通过。"),
("code", PRE + """
img = np.zeros((120, 180, 3), dtype=np.uint8)
# <1> 在 BGR 图上绘制一个红色矩形（左上(20,20)，右下(80,70)，填充）
⟦cv2.rectangle(img, (20, 20), (80, 70), (0, 0, 255), -1)⟧
# <2> 再绘制一个绿色矩形
⟦cv2.rectangle(img, (100, 30), (160, 90), (0, 255, 0), -1)⟧
# <3> 保存图像，结果必须为True
ok = ⟦cv2.imwrite('day10_practice.png', img)⟧
assert ok"""),
("code", """# <4> 读回刚保存的图像
loaded = ⟦cv2.imread('day10_practice.png')⟧
assert loaded is not None and loaded.shape == (120, 180, 3)
# <5> 转RGB并显示
rgb = ⟦cv2.cvtColor(loaded, cv2.COLOR_BGR2RGB)⟧
plt.imshow(rgb)
plt.axis('off')
plt.show()"""),
("code", """# <6> 取红色矩形区域ROI并缩放到宽30、高25
roi = ⟦loaded[20:70, 20:80]⟧
small = ⟦cv2.resize(roi, (30, 25))⟧
assert small.shape == (25, 30, 3)
print('合成图:', loaded.shape, 'ROI:', roi.shape, '缩放ROI:', small.shape)
print('Day10 实训完成')"""),
]

TEST = [
("md", "# 08 限时测试 · Day10（25分钟）\n" + NOTE + "\n\n"
 "数据由代码合成。补齐各空并确保断言通过。"),
("code", PRE + """
# <1> 创建一张高64、宽96、3通道的uint8黑图
img = ⟦np.zeros((64, 96, 3), dtype=np.uint8)⟧
# <2> 在y=8:32, x=10:40画蓝色BGR块
⟦img[8:32, 10:40] = (255, 0, 0)⟧
assert img.shape == (64, 96, 3) and img.dtype == np.uint8"""),
("code", """# <3> 以OpenCV写出图像并读回
assert ⟦cv2.imwrite('day10_test.png', img)⟧
loaded = ⟦cv2.imread('day10_test.png')⟧
assert loaded is not None"""),
("code", """# <4> 取RGB转换图像，通道维度应为3
rgb = ⟦cv2.cvtColor(loaded, cv2.COLOR_BGR2RGB)⟧
assert rgb.shape == (64, 96, 3)
# <5> 提取y=8:32、x=10:40 ROI
roi = ⟦loaded[8:32, 10:40]⟧
assert roi.shape == (24, 30, 3)"""),
("code", """# <6> resize目标宽15、高12
small = ⟦cv2.resize(roi, (15, 12))⟧
assert small.shape == (12, 15, 3)
# <7> 转灰度图，断言结果为二维
gray = ⟦cv2.cvtColor(loaded, cv2.COLOR_BGR2GRAY)⟧
assert gray.shape == (64, 96)
print('Day10限时测试完成:', small.shape, gray.shape)"""),
]

DAY = {
    "id": "day10-opencv-basics", "module": "module3", "day": 10,
    "title": "OpenCV图像基础：NumPy数组、颜色空间、ROI与缩放",
    "difficulty": "基础", "minutes": 180, "dest": "模块三专项训练/Day10_OpenCV图像基础",
    "lesson": LESSON, "demo_extra": DEMO,
    "exercises": {"03_函数名填空": FILL_FN, "04_参数填空": FILL_ARG, "05_完整代码补全": FILL_CODE,
                  "07_独立实训": PRACTICE, "08_限时测试": TEST},
    "bugfix": (BUGS, FIXED), "practice": PRACTICE, "test": TEST,
    "readme": "# Day10 · OpenCV图像基础\n\n"
              "今天学习图像与NumPy数组的关系、shape/dtype、BGR/RGB、imread/imwrite、resize、ROI和灰度转换。\n\n"
              "图片全部由代码合成；Matplotlib显示，无需GUI窗口。课程属于校内教学复刻，不是官方竞赛资源。\n",
}

if __name__ == "__main__":
    rel, tea, spec = build_day(DAY)
    print("built:", rel, "gates:", [(g["student"], g["blanks"]) for g in spec["pairs"]])
