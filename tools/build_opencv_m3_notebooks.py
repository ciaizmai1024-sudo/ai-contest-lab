"""Build 学生组模块三 notebooks (学生版 with 8 blanks; 教师版 with answers + explanations).
Runs inside the notebook image: python tools/build_opencv_m3_notebooks.py
Student file goes to curriculum/releases (visible to students). Teacher file goes to teacher_resources (never mounted)."""
import os
import uuid

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

REL = "curriculum/releases/sample-student-m3-v1"
TEA = "teacher_resources/sample-student-m3-v1"
TITLE_NOTE = ("> **校内功能复刻版**：依据2026年江苏省人工智能工程技术人员职业技能大赛学生组样题"
              "“模块三 银行卡号检测”任务要求制作。数据为合成教学数据，卡号为虚构数字，非官方原始文件。")

HELPERS = '''import io
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from IPython.display import display, Image

import logging
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei", "DejaVu Sans"]
SIZE = (60, 100)  # 数字统一尺寸（宽, 高）

def show(img, title="", gray=False):
    """在 Notebook 中显示图像（BGR 图像会自动转换颜色）"""
    fig = plt.figure(figsize=(6, 3))
    if gray or img.ndim == 2:
        plt.imshow(img, cmap="gray")
    else:
        plt.imshow(img[:, :, ::-1])
    plt.title(title)
    plt.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    display(Image(data=buf.getvalue()))
'''

# Each step: (markdown, [(student_code, teacher_code)] lines are full code, teacher code has answers)
# Student code uses ____ at blank positions, numbered as in the PDF (<1>..<8>).
STEPS = [
    ("## 第1步：读取数字模板，并完成二值化与轮廓检测（PDF 第9页 ①②③）",
     # student
     '''tem = cv2.imread("data/digits_template.png")
tem = cv2.cvtColor(tem, cv2.COLOR_BGR2GRAY)

# 补全 <1>：对 tem 做全局二值化，阈值127，最大值255，类型为 THRESH_BINARY_INV
ref = ____

# 补全 <2>：获取 ref 的外部轮廓，近似方法为 CHAIN_APPROX_SIMPLE
refCnts, _ = ____

refCnts = sorted(refCnts, key=lambda c: cv2.boundingRect(c)[0])
digits = {}
for i, c in enumerate(refCnts):
    x, y, w, h = cv2.boundingRect(c)
    # 补全 <3>：将数字区域 ref[y:y+h, x:x+w] 调整为 SIZE 大小（SIZE 已在辅助单元中定义为 (60, 100)）
    roi = ____
    digits[i] = roi
print("模板数字个数：", len(digits))
show(tem, "数字模板（原图）", gray=True)''',
     # teacher
     '''tem = cv2.imread("data/digits_template.png")
tem = cv2.cvtColor(tem, cv2.COLOR_BGR2GRAY)

# <1> 阈值 127、最大值 255、THRESH_BINARY_INV：黑字变白、白底变黑，便于找轮廓
ref = cv2.threshold(tem, 127, 255, cv2.THRESH_BINARY_INV)[1]

# <2> RETR_EXTERNAL 只取外轮廓；CHAIN_APPROX_SIMPLE 只保留轮廓端点
refCnts, _ = cv2.findContours(ref.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

refCnts = sorted(refCnts, key=lambda c: cv2.boundingRect(c)[0])
digits = {}
for i, c in enumerate(refCnts):
    x, y, w, h = cv2.boundingRect(c)
    # <3> resize 统一为 SIZE (60, 100)，便于之后做模板匹配
    roi = cv2.resize(ref[y:y + h, x:x + w], SIZE)
    digits[i] = roi
print("模板数字个数：", len(digits))
show(tem, "数字模板（原图）", gray=True)'''),

    ("## 第2步：银行卡图像预处理（PDF 第9页 ④⑤⑥）\n"
     "礼帽操作突出“亮的细节”，Sobel 求水平方向梯度，闭运算把相邻数字连成一块。",
     '''img = cv2.imread("data/card_demo_01.png")
img = cv2.resize(img, (300, int(img.shape[0] * 300 / img.shape[1])))
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
rectKernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 3))
sqKernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))

# 补全 <4>：对 gray 进行礼帽操作，核为 rectKernel
tophat = ____

# 补全 <5>：对 tophat 使用 Sobel，ddepth=cv2.CV_32F，dx=1，dy=0，ksize=-1
gradX = ____
gradX = np.absolute(gradX)
mn, mx = gradX.min(), gradX.max()
gradX = (255 * ((gradX - mn) / (mx - mn))).astype("uint8")

# 补全 <6>：对 gradX 做闭运算，核为 rectKernel
gradX = ____
thresh = cv2.threshold(gradX, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, sqKernel)
show(tophat, "礼帽结果", gray=True)''',
     '''img = cv2.imread("data/card_demo_01.png")
img = cv2.resize(img, (300, int(img.shape[0] * 300 / img.shape[1])))
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
rectKernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 3))
sqKernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))

# <4> 礼帽 = 原图 - 开运算：突出比背景亮的细小数字笔画
tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, rectKernel)

# <5> Sobel 水平梯度（CV_32F 防止负数被截断），再取绝对值并归一化到 0-255
gradX = cv2.Sobel(tophat, ddepth=cv2.CV_32F, dx=1, dy=0, ksize=-1)
gradX = np.absolute(gradX)
mn, mx = gradX.min(), gradX.max()
gradX = (255 * ((gradX - mn) / (mx - mn))).astype("uint8")

# <6> 闭运算：先膨胀后腐蚀，把同一组数字之间的缝隙连起来
gradX = cv2.morphologyEx(gradX, cv2.MORPH_CLOSE, rectKernel)
thresh = cv2.threshold(gradX, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, sqKernel)
show(tophat, "礼帽结果", gray=True)'''),

    ("## 第3步：查找数字区域并画出轮廓（PDF 第9页 ⑦）",
     '''cnts, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
locs = []
for c in cnts:
    x, y, w, h = cv2.boundingRect(c)
    ar = w / float(h)
    if 2.5 < ar < 4.5 and 30 < w < 200 and 8 < h < 60:   # 数字组的宽高比范围（教学参数）
        locs.append((x, y, w, h))
locs = sorted(locs, key=lambda b: b[0])

# 补全 <7>：在 tmp 图片上画出 cnts 中的全部轮廓，颜色 (0, 0, 255)，宽度 2
tmp = img.copy()
____
show(tmp, "轮廓可视化")
print("找到数字组：", len(locs))''',
     '''cnts, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
locs = []
for c in cnts:
    x, y, w, h = cv2.boundingRect(c)
    ar = w / float(h)
    if 2.5 < ar < 4.5 and 30 < w < 200 and 8 < h < 60:   # 数字组的宽高比范围（教学参数）
        locs.append((x, y, w, h))
locs = sorted(locs, key=lambda b: b[0])

# <7> 颜色是 BGR，(0,0,255) 为红色；参数 -1 表示画全部轮廓
tmp = img.copy()
cv2.drawContours(tmp, cnts, -1, (0, 0, 255), 2)
show(tmp, "轮廓可视化")
print("找到数字组：", len(locs))'''),

    ("## 第4步：逐个数字模板匹配，得到卡号（PDF 第9页 ⑧）\n"
     "matchTemplate 使用相关系数匹配法（TM_CCOEFF）。得分最大的模板即为识别结果。",
     '''output = []
for (gx, gy, gw, gh) in locs:
    grp = gray[gy - 3:gy + gh + 3, gx - 3:gx + gw + 3]
    grp = cv2.threshold(grp, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    dc, _ = cv2.findContours(grp.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dc = sorted(dc, key=lambda c: cv2.boundingRect(c)[0])
    found = []
    for c in dc:
        x, y, w, h = cv2.boundingRect(c)
        if w < 3 or h < 6:
            continue
        roi = cv2.resize(grp[y:y + h, x:x + w], SIZE)
        scores = []
        for k in range(10):
            # 补全 <8>：使用相关系数匹配法 cv2.TM_CCOEFF，对 roi 与 digits[k] 做模板匹配
            res = ____
            scores.append(res[0][0])
        found.append(int(np.argmax(scores)))
    output.append("".join(map(str, found)))

print("识别结果（按组）：", output)
print("完整卡号：", " ".join(output))''',
     '''output = []
for (gx, gy, gw, gh) in locs:
    grp = gray[gy - 3:gy + gh + 3, gx - 3:gx + gw + 3]
    grp = cv2.threshold(grp, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    dc, _ = cv2.findContours(grp.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dc = sorted(dc, key=lambda c: cv2.boundingRect(c)[0])
    found = []
    for c in dc:
        x, y, w, h = cv2.boundingRect(c)
        if w < 3 or h < 6:
            continue
        roi = cv2.resize(grp[y:y + h, x:x + w], SIZE)
        scores = []
        for k in range(10):
            # <8> TM_CCOEFF：相关系数匹配，结果越大越相似
            res = cv2.matchTemplate(roi, digits[k], cv2.TM_CCOEFF)
            scores.append(res[0][0])
        found.append(int(np.argmax(scores)))
    output.append("".join(map(str, found)))

print("识别结果（按组）：", output)
print("完整卡号：", " ".join(output))'''),
]


def build(path, teacher):
    cells = [new_markdown_cell("# 模块三：银行卡号检测（OpenCV）\n\n" + TITLE_NOTE
                               + "\n\n**任务**：补全 8 处代码（<1>～<8>），运行后输出卡号。"
                               + "\n\n**工作目录**：本 Notebook 与 `data/` 目录位于同一文件夹，请勿移动。"
                               + ("\n\n【教师版：含全部答案与讲解，严禁发给学生】" if teacher else "")),
             new_code_cell(HELPERS)]
    for md, s_code, t_code in STEPS:
        cells.append(new_markdown_cell(md))
        cells.append(new_code_cell(t_code if teacher else s_code))
    cells.append(new_markdown_cell(
        "## 完成检查\n"
        "运行结果应为卡号 **1234 5678 9012 3456**（虚构教学卡号）。若结果不一致，请检查："
        "\n1. 每个 `____` 是否都已替换；\n2. 阈值与颜色空间参数是否与题目一致；\n3. 形态学核是否为 `rectKernel`。"))
    nb = new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                           "language": "python"},
                                             "ai_contest": {"release": "sample-student-m3-v1",
                                                            "version": "teacher" if teacher else "student"}})
    for c in nb.cells:
        c["id"] = uuid.uuid4().hex[:8]
    nbformat.validate(nb)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    nbformat.write(nb, path)
    print("wrote", path)


if __name__ == "__main__":
    build(os.path.join(REL, "模块三_银行卡号识别_学生版.ipynb"), teacher=False)
    build(os.path.join(TEA, "模块三_银行卡号识别_教师答案.ipynb"), teacher=True)
