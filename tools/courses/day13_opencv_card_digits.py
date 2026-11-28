"""Day13 OpenCV综合实训：合成银行卡号数字定位与模板匹配识别。

仅使用 cv2.putText 合成的虚构号码，不接入硬编码识别结果或真实个人资料。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daykit import build_day  # noqa: E402

NOTE = ("> 校内功能复刻版 · Day13银行卡号数字识别。测试号码为程序合成的虚构字符串，"
        "不是实际银行卡号或官方数据。识别结果由轮廓切分与模板匹配计算得到。")
PRE = ("import cv2\nimport numpy as np\nimport matplotlib\nmatplotlib.use('Agg')\n"
       "import matplotlib.pyplot as plt\n"
       "plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']\n"
       "plt.rcParams['axes.unicode_minus'] = False")

HELPERS = """def draw_digits(text, scale=0.8):
    # 在每个字符的独立列中画白色数字，背景为黑色。用于构造可控教学图像。
    img = np.zeros((70, len(text) * 32), dtype=np.uint8)
    for i, ch in enumerate(text):
        cv2.putText(img, ch, (i * 32 + 4, 49), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, 255, 2, cv2.LINE_8)
    return img

def make_templates():
    # 每个数字模板来自OpenCV实际渲染，不存储号码->识别结果映射。
    templates = {}
    for digit in '0123456789':
        canvas = np.zeros((50, 36), dtype=np.uint8)
        cv2.putText(canvas, digit, (4, 39), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, 255, 2, cv2.LINE_8)
        found, _ = cv2.findContours(canvas.copy(), cv2.RETR_EXTERNAL,
                                    cv2.CHAIN_APPROX_SIMPLE)
        x, y, w, h = cv2.boundingRect(max(found, key=cv2.contourArea))
        templates[digit] = cv2.resize(canvas[y:y+h, x:x+w], (24, 32))
    return templates

def recognize_digits(gray, templates):
    # 二值化 -> 外轮廓 -> x坐标排序 -> ROI归一化 -> TM_CCOEFF_NORMED逐模板比较。
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(binary.copy(), cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(c) for c in contours]
    boxes.sort(key=lambda box: box[0])
    predicted, scores = [], []
    for x, y, w, h in boxes:
        if w * h < 20:
            continue
        roi = cv2.resize(binary[y:y+h, x:x+w], (24, 32))
        score_by_digit = {d: float(cv2.matchTemplate(roi, temp,
                         cv2.TM_CCOEFF_NORMED)[0, 0]) for d, temp in templates.items()}
        digit = max(score_by_digit, key=score_by_digit.get)
        predicted.append(digit)
        scores.append(score_by_digit[digit])
    return ''.join(predicted), boxes, scores
"""

LESSON = [
("md", "# Day13 · OpenCV综合实训：银行卡号数字识别\n" + NOTE + "\n\n"
 "**流程**：读取/构造灰度图 → 二值化 → 外轮廓 → 按x排序 → ROI切分 → 统一尺寸 → 模板匹配 → 拼接号码。\n\n"
 "这里合成数字采用等宽字符列便于观察；识别核心仍由阈值、findContours、boundingRect和TM_CCOEFF_NORMED计算。"
 "模板由真实绘制的0~9字符生成，不使用测试号码做答案查表。复杂真实银行卡照片还需要透视矫正、卡号区域定位和去噪，本练习不宣称是生产OCR。"),
("code", PRE + "\nprint('OpenCV', cv2.__version__)"),
("code", PRE + "\n" + HELPERS),
("md", "## 1. 生成虚构样例并查看灰度图\n先由OpenCV绘制虚构数字串；多个不同号码分别作为独立测试样例。"),
("code", """sample_number = '583104276591'       # 虚构测试字符串
card = draw_digits(sample_number)
print('合成图shape:', card.shape, 'dtype:', card.dtype)
plt.figure(figsize=(10, 2))
plt.imshow(card, cmap='gray', vmin=0, vmax=255)
plt.title('程序绘制的虚构号码'); plt.axis('off'); plt.show()"""),
("md", "## 2. 轮廓检测与数字分割\n二值图中每个相互分离的字符是一个外轮廓。boundingRect返回x,y,w,h；"
 "必须按x从小到大排序，findContours的原始顺序不保证字符顺序。"),
("code", """_, binary = cv2.threshold(card, 127, 255, cv2.THRESH_BINARY)
contours, _ = cv2.findContours(binary.copy(), cv2.RETR_EXTERNAL,
                               cv2.CHAIN_APPROX_SIMPLE)
boxes = [cv2.boundingRect(c) for c in contours]
boxes.sort(key=lambda b: b[0])
print('字符轮廓数量:', len(contours))
print('前3个边框:', boxes[:3])
marked = cv2.cvtColor(card, cv2.COLOR_GRAY2BGR)
for x, y, w, h in boxes:
    cv2.rectangle(marked, (x, y), (x+w, y+h), (0, 0, 255), 1)
plt.imshow(cv2.cvtColor(marked, cv2.COLOR_BGR2RGB)); plt.axis('off'); plt.show()"""),
("md", "## 3. 生成0~9模板并识别\n每个字符ROI resize到24×32，逐个与10个模板比较。"
 "`TM_CCOEFF_NORMED`相似度越高越像，取最高分模板。"),
("code", """templates = make_templates()
predicted, boxes, scores = recognize_digits(card, templates)
print('输入虚构字符串:', sample_number)
print('模板识别结果:', predicted)
print('字符数:', len(predicted), '最低匹配分:', round(min(scores), 3))
assert predicted == sample_number
assert len(boxes) == len(sample_number)"""),
("md", "## 4. 多张独立图像验证\n不能只验证一张图。改变号码内容，并为每张图重新运行完整识别函数。"),
("code", """test_numbers = ['1234567890123456', '9081726354', '7003148296']
for text in test_numbers:
    test_img = draw_digits(text)
    got, _, conf = recognize_digits(test_img, templates)
    print('expected=', text, 'predicted=', got, 'min_conf=', round(min(conf), 3))
    assert got == text
print('多样例识别通过:', len(test_numbers))"""),
("md", "## 5. 错误类型与局限\n- ROI顺序必须按x排序，否则号码顺序错。\n- 模板、测试字形差异较大时相似度会下降；要提高鲁棒性需多字体/尺度模板。\n"
 "- 字符粘连会成为一个轮廓；噪声会增加轮廓数量，需要形态学或面积过滤。\n"
 "- 本合成数据字形和背景非常干净，结果不能当作真实银行卡识别准确率。\n\n"
 "**课堂任务**：尝试将模板字体换成`FONT_HERSHEY_DUPLEX`，观察匹配分数和错误。"),
]

DEMO = [("md", "教师演示：先打乱轮廓顺序而不按x排序，观察字符串变化；再把测试字号改小，讨论模板分布差异。"),
("code", """# 展示同一图像的逐字符最优相似度与位置
for i, (x, y, w, h) in enumerate(boxes[:5]):
    roi = cv2.resize(binary[y:y+h, x:x+w], (24, 32))
    ranked = sorted(((d, float(cv2.matchTemplate(roi, t, cv2.TM_CCOEFF_NORMED)[0, 0]))
                     for d, t in templates.items()), key=lambda item: item[1], reverse=True)
    print(i, 'x=', x, '预测=', ranked[0][0], 'top2=', [(d, round(s, 3)) for d, s in ranked[:2]])""")]

FILL_FN = [("md", "# 03 函数名填空\n" + NOTE + "\n\n只填写关键函数名。"),
("code", PRE + "\n" + HELPERS + """
img = draw_digits('314159')
templates = make_templates()
# <1> 灰度图二值化
_, bw = cv2.⦇threshold⦈(img, 127, 255, cv2.THRESH_BINARY)
# <2> 提取外轮廓
contours, _ = cv2.⦇findContours⦈(bw.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print('轮廓数:', len(contours))"""),
("code", """# <3> 获取每个轮廓的外接矩形
boxes = list(map(cv2.⦇boundingRect⦈, contours))
boxes.sort(key=lambda b: b[0])
# <4> 按轮廓ROI裁切并缩放到模板尺寸
x, y, w, h = boxes[0]
roi = cv2.resize(bw[y:y+h, x:x+w], (24, 32))
# <5> 用相关系数模板匹配一位数字
response = cv2.⦇matchTemplate⦈(roi, templates['3'], cv2.TM_CCOEFF_NORMED)
print('数字3相似度:', round(float(response[0, 0]), 3))"""),]

FILL_ARG = [("md", "# 04 参数填空\n" + NOTE + "\n\n填入方法参数、排序键和ROI坐标。"),
("code", PRE + "\n" + HELPERS + """
img = draw_digits('2048')
templates = make_templates()
# <1> 使用二值阈值127、最大值255、普通二值化
_, bw = cv2.threshold(img, 127, 255, ⦃cv2.THRESH_BINARY⦄)
# <2> 只取外轮廓，使用简单链近似
contours, _ = cv2.findContours(bw.copy(), ⦃cv2.RETR_EXTERNAL⦄,
                               method=cv2.CHAIN_APPROX_SIMPLE)
# <3> 按x坐标排序
boxes = sorted((cv2.boundingRect(c) for c in contours), key=⦃lambda b: b[0]⦄)
assert len(boxes) == 4"""),
("code", """x, y, w, h = boxes[0]
# <4> ROI先写行(y)，再写列(x)
roi = bw[⦃y:y+h, x:x+w⦄]
# <5> 将ROI缩放为宽24、高32（OpenCV参数宽、高）
normalized = cv2.resize(roi, ⦃(24, 32)⦄)
assert normalized.shape == (32, 24)
# <6> CCOEFF_NORMED方法取最高相似度
scores = cv2.matchTemplate(normalized, templates['2'], ⦃cv2.TM_CCOEFF_NORMED⦄)
print('score:', round(float(scores[0, 0]), 3))"""),]

FILL_CODE = [("md", "# 05 完整代码补全\n" + NOTE + "\n\n每空补出完整代码语句。"),
("code", PRE + "\n" + HELPERS + """
number = '472901'
card = draw_digits(number)
# <1> 建立0到9的模板字典
⟦templates = make_templates()⟧
# <2> 对输入卡号图像进行识别
⟦predicted, boxes, scores = recognize_digits(card, templates)⟧
assert predicted == number
print('识别结果:', predicted)"""),
("code", """# <3> 对另一张独立测试图像识别并验证
other = draw_digits('1357902468')
⟦other_result, other_boxes, other_scores = recognize_digits(other, templates)⟧
assert other_result == '1357902468'
# <4> 确保字符数与检测框数量一致
⟦assert len(other_result) == len(other_boxes) == 10⟧
print('第二样例通过:', other_result)"""),]

BUGS = [("md", "# 06 错误修复\n" + NOTE + "\n\n每格先真实报错，再修正并通过断言。"),
("md", "### 错误1：轮廓框没有按x排序，字符顺序不稳定"),
("code", """import cv2
import numpy as np
img = np.zeros((50, 100), dtype=np.uint8)
cv2.rectangle(img, (70, 10), (80, 35), 255, -1)
cv2.rectangle(img, (20, 10), (30, 35), 255, -1)
cs = cv2.findContours(img.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
boxes = [cv2.boundingRect(c) for c in cs]
boxes.sort(key=lambda b: b[4])
assert boxes[0][0] < boxes[1][0]
print('修复1')"""),
("md", "### 错误2：resize宽高顺序写反导致ROI尺寸不符"),
("code", """import cv2
import numpy as np
roi = np.zeros((32, 24), dtype=np.uint8)
normalized = cv2.resize(roi, (32, 24))
assert normalized.shape == (32, 24)
print('修复2')"""),
("md", "### 错误3：模板匹配method编号非法"),
("code", """import cv2
import numpy as np
roi = np.zeros((24, 24), dtype=np.uint8)
cv2.circle(roi, (12, 12), 6, 255, -1)
score = cv2.matchTemplate(roi, roi, 99)
assert score.shape == (1, 1)
print('修复3')"""),
("md", "### 错误4：minMaxLoc取错字段，混淆minLoc与maxLoc"),
("code", """import cv2
import numpy as np
response = np.array([[0.9, 0.1]], dtype=np.float32)
min_val, _, min_loc, max_loc = cv2.minMaxLoc(response)
max_val = min_val        # 错误：把最小值当最高相似度
assert max_val > 0.8
print('修复4')"""),
("md", "### 错误5：识别模板字典没有先创建"),
("code", """import cv2
import numpy as np
img = np.zeros((10, 10), dtype=np.uint8)
score = cv2.matchTemplate(img, templates['3'], cv2.TM_CCOEFF_NORMED)
assert score.size > 0
print('修复5')"""),]
FIXED = [("md", ""),
("code", """import cv2
import numpy as np
img = np.zeros((50, 100), dtype=np.uint8)
cv2.rectangle(img, (70, 10), (80, 35), 255, -1)
cv2.rectangle(img, (20, 10), (30, 35), 255, -1)
cs = cv2.findContours(img.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
boxes = sorted((cv2.boundingRect(c) for c in cs), key=lambda b: b[0])
assert boxes[0][0] < boxes[1][0]
print('修复1')"""),
("md", ""),
("code", """import cv2
import numpy as np
roi = np.zeros((32, 24), dtype=np.uint8)
normalized = cv2.resize(roi, (24, 32))
assert normalized.shape == (32, 24)
print('修复2')"""),
("md", ""),
("code", """import cv2
import numpy as np
roi = np.zeros((24, 24), dtype=np.uint8)
cv2.circle(roi, (12, 12), 6, 255, -1)
score = cv2.matchTemplate(roi, roi, cv2.TM_CCOEFF_NORMED)
assert score.shape == (1, 1) and abs(float(score[0, 0]) - 1) < 1e-5
print('修复3')"""),
("md", ""),
("code", """import cv2
import numpy as np
response = np.array([[0.9, 0.1]], dtype=np.float32)
min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(response)
assert max_loc == (0, 0) and abs(float(max_val) - 0.9) < 1e-6
print('修复4')"""),
("md", ""),
("code", """import cv2
import numpy as np
img = np.zeros((10, 10), dtype=np.uint8)
templates = {'3': np.zeros((10, 10), dtype=np.uint8)}
score = cv2.matchTemplate(img, templates['3'], cv2.TM_CCOEFF_NORMED)
assert score.size > 0
print('修复5')"""),]

PRACTICE = [("md", "# 07 独立实训 · 虚构号码识别\n" + NOTE + "\n\n"
 "实现端到端处理：二值化→轮廓→排序→模板比对；对至少三张不同合成号码图验证。"),
("code", PRE + "\n" + HELPERS + """
# <1> 建立数字模板
templates = ⟦make_templates()⟧
# <2> 准备两张不同虚构号码测试图
cases = ['60294817', '3141592653', '8072164930']
for expected in cases:
    test_image = draw_digits(expected)
    # <3> 调用实际识别算法，不使用号码查表
    result, boxes, confidence = ⟦recognize_digits(test_image, templates)⟧
    assert result == expected
    assert len(result) == len(boxes) == len(expected)
    print(expected, '->', result, '最低分', round(min(confidence), 3))"""),
("code", """# <4> 可视化最后一张图的分割框
binary = cv2.threshold(test_image, 127, 255, cv2.THRESH_BINARY)[1]
found = cv2.findContours(binary.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
canvas = cv2.cvtColor(test_image, cv2.COLOR_GRAY2BGR)
for c in found:
    x, y, w, h = cv2.boundingRect(c)
    cv2.rectangle(canvas, (x, y), (x+w, y+h), (0, 0, 255), 1)
plt.imshow(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)); plt.axis('off'); plt.show()
print('全部样例识别成功')"""),]
TEST = [("md", "# 08 限时测试 · Day13（35分钟）\n" + NOTE + "\n\n独立完成模板生成、识别、双样例验证。"),
("code", PRE + "\n" + HELPERS + """
# <1> 建立模板
T = ⟦make_templates()⟧
# <2> 第一个测试图实际识别
n1 = '1928374650'
r1, b1, s1 = ⟦recognize_digits(draw_digits(n1), T)⟧
assert r1 == n1 and len(b1) == len(n1)"""),
("code", """# <3> 第二个独立测试字符串
n2 = '560281'
r2, b2, s2 = ⟦recognize_digits(draw_digits(n2), T)⟧
assert r2 == n2 and len(b2) == len(n2)
# <4> 汇总并检查最小相似度有效
assert min(s1 + s2) > 0.8
print('测试1:', r1, '测试2:', r2, '最低相似度:', round(min(s1+s2), 3))"""),]

DAY={"id":"day13-opencv-card-digits","module":"module3","day":13,
"title":"模块三综合实训：合成银行卡号轮廓分割与模板匹配识别","difficulty":"综合","minutes":240,
"dest":"模块三专项训练/Day13_银行卡号识别综合","lesson":LESSON,"demo_extra":DEMO,
"exercises":{"03_函数名填空":FILL_FN,"04_参数填空":FILL_ARG,"05_完整代码补全":FILL_CODE,"07_独立实训":PRACTICE,"08_限时测试":TEST},
"bugfix":(BUGS,FIXED),"practice":PRACTICE,"test":TEST,
"readme":"# Day13 · OpenCV银行卡号识别综合实训\n\n使用程序绘制的虚构字符图，学习阈值、轮廓、字符排序、ROI尺寸归一化和TM_CCOEFF_NORMED模板识别；至少多张独立测试图。识别结果由算法计算，不将号码作为查表答案。\n\n这不是官方数据资源、不是实际银行卡OCR性能评测，也不包含真实个人信息。\n"}
if __name__ == '__main__':
    rel,tea,spec=build_day(DAY)
    print('built:',rel,'gates:',[(g['student'],g['blanks']) for g in spec['pairs']])
