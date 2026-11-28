"""Day12 OpenCV轮廓、ROI字符切分与模板匹配。合成数字图案。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = "> 校内功能复刻版 · Day12轮廓与模板匹配。字符和模板均为程序合成。"
PRE = ("import cv2\nimport numpy as np\nimport matplotlib\nmatplotlib.use('Agg')\n"
       "import matplotlib.pyplot as plt\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False")

LESSON = [
("md", "# Day12 · 轮廓检测与模板匹配\n" + NOTE + "\n\n"
 "**目标**：用findContours找外轮廓；boundingRect得到ROI；画矩形/轮廓；用matchTemplate找匹配位置。\n\n"
 "轮廓通常要求单通道二值图。OpenCV 4返回`contours, hierarchy`。`boundingRect`给`x,y,w,h`，"
 "注意图像坐标x是列、y是行。"),
("code", PRE + "\nprint('OpenCV', cv2.__version__)"),
("md", "## 1. findContours：查找前景边界\n`RETR_EXTERNAL`只取最外层轮廓；`CHAIN_APPROX_SIMPLE`压缩水平/垂直线段上的冗余点。"),
("code", """bw = np.zeros((100, 150), dtype=np.uint8)
cv2.rectangle(bw, (20, 25), (60, 75), 255, -1)
cv2.circle(bw, (105, 50), 18, 255, -1)
contours, hierarchy = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
print('轮廓数:', len(contours), 'hierarchy shape:', hierarchy.shape)
print('每个轮廓点数:', [len(c) for c in contours])"""),
("md", "## 2. boundingRect与ROI\n按轮廓面积排序后，对每个轮廓取边界框；ROI切片仍按`img[y:y+h, x:x+w]`。"),
("code", """boxes = [cv2.boundingRect(c) for c in contours]
boxes.sort(key=lambda b: b[0])
for i, (x, y, w, h) in enumerate(boxes):
    roi = bw[y:y+h, x:x+w]
    print(i, 'x,y,w,h=', (x, y, w, h), 'ROI=', roi.shape)"""),
("md", "## 3. drawContours和rectangle\n绘制到彩色副本上，不修改原始二值图；轮廓索引`-1`代表全部轮廓。"),
("code", """canvas = cv2.cvtColor(bw, cv2.COLOR_GRAY2BGR)
cv2.drawContours(canvas, contours, -1, (0, 255, 0), 2)
for x, y, w, h in boxes:
    cv2.rectangle(canvas, (x, y), (x+w, y+h), (0, 0, 255), 1)
plt.imshow(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)); plt.axis('off'); plt.show()"""),
("md", "## 4. 模板匹配：matchTemplate + minMaxLoc\n"
 "匹配结果是二维相似度图，最大值坐标是左上角。`TM_CCOEFF_NORMED`越接近1越相似，取最大值；"
 "不同方法（如`TM_SQDIFF`）应该取最小值。模板宽高不能大于搜索图。"),
("code", """# 合成一个L形模板（白色笔画、黑色背景）
template = np.zeros((24, 16), dtype=np.uint8)
cv2.line(template, (3, 2), (3, 20), 255, 3)
cv2.line(template, (3, 20), (12, 20), 255, 3)
scene = np.full((80, 120), 80, dtype=np.uint8)
scene[35:59, 52:68] = template
# 加入一个不同形状的干扰块
cv2.rectangle(scene, (12, 18), (30, 55), 255, 2)
response = cv2.matchTemplate(scene, template, cv2.TM_CCOEFF_NORMED)
min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(response)
print('最高相似度:', round(max_val, 3), '左上坐标:', max_loc)
assert max_loc == (52, 35)
matched = cv2.cvtColor(scene, cv2.COLOR_GRAY2BGR)
th, tw = template.shape
cv2.rectangle(matched, max_loc, (max_loc[0]+tw, max_loc[1]+th), (0, 0, 255), 1)
plt.imshow(cv2.cvtColor(matched, cv2.COLOR_BGR2RGB)); plt.title('红框是模板匹配位置'); plt.axis('off'); plt.show()"""),
("md", "## 5. 模板匹配方法的最优方向\n"
 "`TM_CCOEFF`/`TM_CCOEFF_NORMED`/`TM_CCORR`系列通常`maxLoc`最优；"
 "`TM_SQDIFF`/`TM_SQDIFF_NORMED`误差越小越好，取`minLoc`。\n\n"
 "**边界框排序**：轮廓返回顺序不保证从左到右，字符识别前应按`x`坐标排序。"),
]

DEMO = [("md", "教师演示：把模板图放入搜索图的不同位置，比较maxLoc；再改成TM_SQDIFF_NORMED，说明应看minLoc。"),
("code", """# 两种方法演示：同一template在scene里搜索
r1 = cv2.matchTemplate(scene, template, cv2.TM_CCOEFF_NORMED)
_, max_score, _, best = cv2.minMaxLoc(r1)
r2 = cv2.matchTemplate(scene, template, cv2.TM_SQDIFF_NORMED)
min_error, _, min_best, _ = cv2.minMaxLoc(r2)
print('CCOEFF_NORMED -> 取最大:', best, round(max_score, 3))
print('SQDIFF_NORMED -> 取最小:', min_best, round(min_error, 5))
assert best == min_best == (52, 35)""")]

FILL_FN = [("md", "# 03 函数名填空\n" + NOTE + "\n\n只填写函数名。"),
("code", PRE + """
bw = np.zeros((50, 80), dtype=np.uint8)
cv2.rectangle(bw, (10, 10), (30, 35), 255, -1)
# <1> 查找外轮廓
contours, hierarchy = cv2.⦇findContours⦈(bw.copy(), cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
assert len(contours) == 1
print('轮廓数:', len(contours))"""),
("code", """# <2> 计算轮廓边界矩形
x, y, w, h = cv2.⦇boundingRect⦈(contours[0])
print(x, y, w, h)
# <3> 绘制全部轮廓
canvas = cv2.cvtColor(bw, cv2.COLOR_GRAY2BGR)
cv2.⦇drawContours⦈(canvas, contours, -1, (0, 255, 0), 1)"""),
("code", """# <4> 运行模板匹配
res = cv2.⦇matchTemplate⦈(bw, bw[y:y+h, x:x+w], cv2.TM_CCOEFF_NORMED)
# <5> 找响应图的最小/最大值及位置
min_val, max_val, min_loc, max_loc = cv2.⦇minMaxLoc⦈(res)
print('最相似位置:', max_loc)"""),]

FILL_ARG = [("md", "# 04 参数填空\n" + NOTE + "\n\n补齐轮廓模式、方法或绘制坐标参数。"),
("code", PRE + """
bw = np.zeros((60, 80), dtype=np.uint8)
cv2.rectangle(bw, (15, 10), (45, 50), 255, -1)
# <1> 只查最外层轮廓
contours, _ = cv2.findContours(bw.copy(), mode=⦃cv2.RETR_EXTERNAL⦄,
                               method=cv2.CHAIN_APPROX_SIMPLE)
assert len(contours) == 1"""),
("code", """# <2> 简化轮廓点
contours, _ = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL,
                               ⦃cv2.CHAIN_APPROX_SIMPLE⦄)
# <3> 取轮廓ROI：先y再x
rect = cv2.boundingRect(contours[0])
x, y, w, h = rect
roi = bw[⦃y:y+h, x:x+w⦄]
assert roi.shape == (41, 31)"""),
("code", """canvas = cv2.cvtColor(bw, cv2.COLOR_GRAY2BGR)
# <4> 画所有轮廓（轮廓索引填写-1）
cv2.drawContours(canvas, contours, ⦃-1⦄, (0, 255, 0), 2)
# <5> 模板匹配采用归一化相关系数（填写方法常量）
res = cv2.matchTemplate(roi, roi, ⦃cv2.TM_CCOEFF_NORMED⦄)
# <6> 此方法相似度越高越好，取maxLoc
_, _, _, loc = cv2.minMaxLoc(res)
assert loc == (0, 0)
print('匹配位置:', loc)"""),]

FILL_CODE = [("md", "# 05 完整代码补全\n" + NOTE + "\n\n补全完整调用。"),
("code", PRE + """
bw = np.zeros((60, 90), dtype=np.uint8)
cv2.rectangle(bw, (20, 15), (55, 45), 255, -1)
cv2.circle(bw, (37, 30), 5, 0, -1)
# <1> 查找外轮廓，使用CHAIN_APPROX_SIMPLE
⟦found, tree = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)⟧
assert len(found) == 1
contours = found"""),
("code", """# <2> 获取第一个轮廓的边界框
⟦rect = cv2.boundingRect(contours[0])⟧
x, y, w, h = rect
roi = bw[y:y+h, x:x+w]
assert roi.shape == (31, 36)"""),
("code", """# <3> 对原图与ROI做模板匹配（归一化相关系数）
⟦response = cv2.matchTemplate(bw, roi, cv2.TM_CCOEFF_NORMED)⟧
# <4> 取最大相似度与左上位置
⟦min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(response)⟧
assert max_loc == (20, 15)
print('best:', max_loc, round(max_val, 3))"""),]

BUGS = [("md", "# 06 错误修复\n" + NOTE + "\n\n修正后必须有assert通过。"),
("md", "### 错误1：findContours返回值第一个是轮廓tuple，不是带shape属性的数组"),
("code", """import cv2
import numpy as np
bw = np.zeros((30, 40), dtype=np.uint8)
cv2.rectangle(bw, (5, 5), (20, 25), 255, -1)
contours, hierarchy = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print(contours.shape)
print('修复1')"""),
("md", "### 错误2：把x,y,w,h误当成右下角坐标"),
("code", """import cv2
import numpy as np
bw = np.zeros((40, 60), dtype=np.uint8)
cv2.rectangle(bw, (10, 5), (30, 25), 255, -1)
c = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0][0]
x, y, w, h = cv2.boundingRect(c)
roi = bw[y:h, x:w]
assert roi.shape == (21, 21)
print('修复2')"""),
("md", "### 错误3：matchTemplate的method编号无效（必须使用已定义的匹配方法）"),
("code", """import cv2
import numpy as np
search = np.zeros((20, 20), dtype=np.uint8)
template = np.zeros((8, 8), dtype=np.uint8)
res = cv2.matchTemplate(search, template, 99)
assert res.size > 0
print('修复3')"""),
("md", "### 错误4：SQDIFF方法错取最大值坐标"),
("code", """import cv2
import numpy as np
search = np.zeros((30, 40), dtype=np.uint8)
t = np.zeros((8, 8), dtype=np.uint8)
t[2:6, 2:6] = 255
search[10:18, 20:28] = t
r = cv2.matchTemplate(search, t, cv2.TM_SQDIFF_NORMED)
_, _, _, loc = cv2.minMaxLoc(r)
assert loc == (20, 10)
print('修复4')"""),
("md", "### 错误5：轮廓ROI切片把x/y轴顺序颠倒"),
("code", """import cv2
import numpy as np
bw = np.zeros((60, 80), dtype=np.uint8)
cv2.rectangle(bw, (10, 8), (40, 28), 255, -1)
c = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0][0]
x, y, w, h = cv2.boundingRect(c)
roi = bw[x:x+w, y:y+h]
assert roi.shape == (21, 31)
print('修复5')"""),]
FIXED = [("md", ""),
("code", """import cv2
import numpy as np
bw = np.zeros((30, 40), dtype=np.uint8)
cv2.rectangle(bw, (5, 5), (20, 25), 255, -1)
contours, hierarchy = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
assert len(contours) == 1
print('修复1')"""),
("md", ""),
("code", """import cv2
import numpy as np
bw = np.zeros((40, 60), dtype=np.uint8)
cv2.rectangle(bw, (10, 5), (30, 25), 255, -1)
c = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0][0]
x, y, w, h = cv2.boundingRect(c)
roi = bw[y:y+h, x:x+w]
assert roi.shape == (21, 21)
print('修复2')"""),
("md", ""),
("code", """import cv2
import numpy as np
search = np.zeros((30, 30), dtype=np.uint8)
template = np.zeros((10, 10), dtype=np.uint8)
res = cv2.matchTemplate(search, template, cv2.TM_CCOEFF_NORMED)
assert res.shape == (21, 21)
_, max_val, _, max_loc = cv2.minMaxLoc(res)
print('修复3:', max_loc, max_val)"""),
("md", ""),
("code", """import cv2
import numpy as np
search = np.zeros((30, 40), dtype=np.uint8)
t = np.zeros((8, 8), dtype=np.uint8)
t[2:6, 2:6] = 255
search[10:18, 20:28] = t
r = cv2.matchTemplate(search, t, cv2.TM_SQDIFF_NORMED)
min_val, _, min_loc, _ = cv2.minMaxLoc(r)
assert min_loc == (20, 10)
print('修复4')"""),
("md", ""),
("code", """import cv2
import numpy as np
bw = np.zeros((60, 80), dtype=np.uint8)
cv2.rectangle(bw, (10, 8), (40, 28), 255, -1)
c = cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0][0]
x, y, w, h = cv2.boundingRect(c)
roi = bw[y:y+h, x:x+w]
assert roi.shape == (21, 31)
print('修复5')"""),]

PRACTICE = [("md", "# 07 独立实训 · 合成编号定位\n" + NOTE + "\n\n在搜索图中找到一个合成L形字符，框出轮廓，并用模板匹配确认左上坐标。"),
("code", PRE + """
# 建立简单L形字符模板和搜索图
template = np.zeros((20, 14), dtype=np.uint8)
cv2.line(template, (3, 2), (3, 17), 255, 3)
cv2.line(template, (3, 17), (11, 17), 255, 3)
search = np.zeros((70, 100), dtype=np.uint8)
search[32:52, 61:75] = template
# <1> 从search查找外轮廓
contours, _ = ⟦cv2.findContours(search.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)⟧
assert len(contours) == 1"""),
("code", """# <2> 取边界矩形
x, y, w, h = ⟦cv2.boundingRect(contours[0])⟧
# <3> 用模板匹配，并求最大相关系数位置
response = ⟦cv2.matchTemplate(search, template, cv2.TM_CCOEFF_NORMED)⟧
_, score, _, loc = ⟦cv2.minMaxLoc(response)⟧
assert loc == (61, 32) and score > 0.99
print('框:', (x, y, w, h), '匹配:', loc, round(score, 3))"""),
("code", """# <4> 在彩色副本上画矩形
canvas = cv2.cvtColor(search, cv2.COLOR_GRAY2BGR)
⟦cv2.rectangle(canvas, (x, y), (x+w, y+h), (0, 0, 255), 1)⟧
# <5> 显示搜索图及匹配框
plt.imshow(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)); plt.axis('off'); plt.show()
print('Day12实训完成')"""),]
TEST = [("md", "# 08 限时测试 · Day12（30分钟）\n" + NOTE + "\n\n完成轮廓框与模板匹配，所有断言通过。"),
("code", PRE + """
bw = np.zeros((60, 90), dtype=np.uint8)
cv2.rectangle(bw, (32, 18), (51, 43), 255, -1)
cv2.circle(bw, (42, 30), 4, 0, -1)   # 加入黑色孔洞，避免模板零方差
# <1> 查找外轮廓，取返回值中的轮廓列表
contours = ⟦cv2.findContours(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]⟧
assert len(contours) == 1
# <2> 取轮廓边界框
x, y, w, h = ⟦cv2.boundingRect(contours[0])⟧
assert (x, y, w, h) == (32, 18, 20, 26)"""),
("code", """template = bw[y:y+h, x:x+w]
# <3> 用归一化相关系数匹配整个图像和模板
res = ⟦cv2.matchTemplate(bw, template, cv2.TM_CCOEFF_NORMED)⟧
# <4> 取得最大相似度位置
_, score, _, loc = ⟦cv2.minMaxLoc(res)⟧
assert loc == (x, y) and score > 0.99
# <5> 画出检测框并确认尺寸
canvas = cv2.cvtColor(bw, cv2.COLOR_GRAY2BGR)
⟦cv2.rectangle(canvas, (x, y), (x+w, y+h), (0, 0, 255), 1)⟧
assert canvas.shape == (60, 90, 3)
print('Day12测试通过:', loc, round(score, 3))"""),]

DAY={"id":"day12-opencv-contours-template","module":"module3","day":12,
"title":"OpenCV轮廓检测、ROI字符分割与模板匹配","difficulty":"进阶","minutes":210,
"dest":"模块三专项训练/Day12_轮廓与模板匹配","lesson":LESSON,"demo_extra":DEMO,
"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},
"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day12 · 轮廓检测与模板匹配\n\nfindContours、boundingRect、ROI切分、drawContours/rectangle、matchTemplate、minMaxLoc。模板和字符均为代码合成，不代表真实OCR准确率。\n"}
if __name__ == '__main__':
    rel,tea,spec=build_day(DAY)
    print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
