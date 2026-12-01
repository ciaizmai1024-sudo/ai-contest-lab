#!/usr/bin/env python3
"""Add a complete, runnable Module-3 walkthrough to the unpublished worker course."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'shared'))
from course_manifest import tree_checksum
RID='sample-worker-m3-v1'
RELEASE=ROOT/'curriculum/releases'/RID
MANIFEST=ROOT/'curriculum/manifest.json'

def md(s): return {'cell_type':'markdown','metadata':{},'source':s.splitlines(keepends=True)}
def code(s): return {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':s.splitlines(keepends=True)}

def build(publish=False):
    cells=[
      md('''# 职工组模块三：银行卡号检测（八个考点完整讲解）\n\n依据职工组官方任务书第7页模块三8处代码补全要求，逐步讲解并运行一条完整OpenCV流水线。任务书未提供`task3.tar`，本课图像为校内合成示例，卡号为虚构数字，不是官方原始资源。\n\n完成后请再打开同目录的`模块三_银行卡号识别_职工版.ipynb`独立练习。练习本保留8处空位，没有答案或自动评分。\n\n## 8个PDF考点\n1. 全局二值化：阈值127、最大值255、`THRESH_BINARY_INV`。\n2. 外轮廓：`RETR_EXTERNAL`与`CHAIN_APPROX_SIMPLE`。\n3. 数字ROI缩放到`(60, 100)`（宽、高）。\n4. 对灰度卡片做礼帽形态学操作，使用矩形核。\n5. Sobel：`CV_32F, dx=1, dy=0, ksize=-1`。\n6. 对梯度图做闭运算并使用矩形核。\n7. 在图像副本上画全部轮廓，红色`(0,0,255)`、线宽2。\n8. `matchTemplate`使用相关系数匹配法`TM_CCOEFF`。'''),
      md('## 0. 导入与显示工具'),
      code('''import os, io, cv2, numpy as np, matplotlib
if os.environ.get("AI_CONTEST_HEADLESS_TEST") != "1":
    from IPython import get_ipython
    ip = get_ipython()
    if ip is not None:
        ip.run_line_magic("matplotlib", "inline")
import matplotlib.pyplot as plt
from IPython.display import display, Image
SIZE = (60, 100)  # OpenCV resize按(宽, 高)传入

def show(img, title="", gray=False):
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.imshow(img, cmap="gray" if gray or img.ndim == 2 else None)
    if img.ndim == 3:
        ax.images[-1].set_data(img[:, :, ::-1])  # BGR转RGB供Matplotlib显示
    ax.set_title(title); ax.axis("off")
    buf = io.BytesIO(); fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig); display(Image(data=buf.getvalue()))

print("OpenCV", cv2.__version__, "Matplotlib backend", matplotlib.get_backend())'''),
      md('## 1–3. 模板二值化、外轮廓与ROI缩放\n先把模板灰度化。反色二值化使数字成为前景；只找外轮廓，再按横坐标排序，令数字索引与模板数字对应。'),
      code('''template_path = "data/digits_template.png"
tem = cv2.imread(template_path)
assert tem is not None, f"找不到模板图：{template_path}"
tem = cv2.cvtColor(tem, cv2.COLOR_BGR2GRAY)
# 考点1：阈值127、最大值255、反色二值化
ref = cv2.threshold(tem, 127, 255, cv2.THRESH_BINARY_INV)[1]
# 考点2：只取外轮廓，并用CHAIN_APPROX_SIMPLE压缩轮廓点
refCnts, _ = cv2.findContours(ref.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
refCnts = sorted(refCnts, key=lambda c: cv2.boundingRect(c)[0])
assert len(refCnts) == 10, f"预期10个数字模板，实际{len(refCnts)}"
digits = {}
for number, contour in enumerate(refCnts):
    x, y, w, h = cv2.boundingRect(contour)
    # 考点3：resize的dsize是(宽, 高)
    digits[number] = cv2.resize(ref[y:y+h, x:x+w], SIZE)
print("数字模板数：", len(digits), "单个模板shape：", digits[0].shape)
show(tem, "模板图（灰度）", gray=True)
show(ref, "考点1：反色二值化结果", gray=True)'''),
      md('## 4–6. 卡片灰度图、礼帽、Sobel与闭运算\n礼帽操作突出比结构元素小的亮细节；横向Sobel增强数字笔画的水平变化；闭运算把相邻笔画连接成候选区域。'),
      code('''card_path = "data/card_demo_01.png"
img = cv2.imread(card_path)
assert img is not None, f"找不到卡片图：{card_path}"
img = cv2.resize(img, (300, int(img.shape[0] * 300 / img.shape[1])))
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
rectKernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 3))
sqKernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
# 考点4：礼帽操作，kernel为矩形核
hat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, rectKernel)
# 考点5：指定float32深度与x方向一阶Sobel
gradX = cv2.Sobel(hat, ddepth=cv2.CV_32F, dx=1, dy=0, ksize=-1)
gradX = np.absolute(gradX)
mn, mx = float(gradX.min()), float(gradX.max())
if mx > mn:
    gradX = (255 * ((gradX - mn) / (mx - mn))).astype("uint8")
else:
    gradX = np.zeros_like(gradX, dtype="uint8")
# 考点6：对梯度图做闭运算，使用矩形核
closed = cv2.morphologyEx(gradX, cv2.MORPH_CLOSE, rectKernel)
thresh = cv2.threshold(closed, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, sqKernel)
show(hat, "考点4：礼帽", gray=True)
show(gradX, "考点5：Sobel dx=1, dy=0", gray=True)
show(thresh, "考点6：闭运算与Otsu候选区域", gray=True)'''),
      md('## 7. 找候选数字组并绘制轮廓\n轮廓检测使用外轮廓；宽高比和宽高范围是本合成样例的候选筛选参数，不是任务书规定的统一数值。'),
      code('''cnts, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
locs = []
for contour in cnts:
    x, y, w, h = cv2.boundingRect(contour)
    ar = w / float(h)
    if 2.5 < ar < 4.5 and 30 < w < 200 and 8 < h < 60:
        locs.append((x, y, w, h))
locs = sorted(locs, key=lambda box: box[0])
# 考点7：在副本上画全部轮廓，BGR红色、线宽2
contour_image = img.copy()
cv2.drawContours(contour_image, cnts, -1, (0, 0, 255), 2)
show(contour_image, "考点7：全部外轮廓（红色）")
print("候选数字组：", len(locs))'''),
      md('## 8. 使用模板匹配识别数字\n每个候选组内再次分割字符，统一resize到模板尺寸。`TM_CCOEFF`是相关系数匹配；得分最大者作为该字符的预测数字。'),
      code('''output = []
for (gx, gy, gw, gh) in locs:
    grp = gray[max(0, gy-3):min(gray.shape[0], gy+gh+3), max(0, gx-3):min(gray.shape[1], gx+gw+3)]
    grp = cv2.threshold(grp, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    digit_contours, _ = cv2.findContours(grp.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    digit_contours = sorted(digit_contours, key=lambda c: cv2.boundingRect(c)[0])
    found = []
    for contour in digit_contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w < 3 or h < 6:
            continue
        roi = cv2.resize(grp[y:y+h, x:x+w], SIZE)
        scores = []
        for number in range(10):
            # 考点8：TM_CCOEFF，返回相似度矩阵
            match = cv2.matchTemplate(roi, digits[number], cv2.TM_CCOEFF)
            scores.append(float(match[0, 0]))
        found.append(int(np.argmax(scores)))
    output.append("".join(map(str, found)))
print("识别结果（按组）：", output)
card_number = " ".join(output)
print("合成样例结果：", card_number)
assert card_number == "1234 5678 9012 3456", f"与合成样例期望不符：{card_number}"'''),
      md('## PDF考点核对\n- <1> `threshold(tem,127,255,THRESH_BINARY_INV)`\n- <2> `findContours(...,RETR_EXTERNAL,CHAIN_APPROX_SIMPLE)`\n- <3> `resize(roi,(60,100))`\n- <4> `morphologyEx(gray,MORPH_TOPHAT,rectKernel)`\n- <5> `Sobel(...,CV_32F,1,0,ksize=-1)`\n- <6> `morphologyEx(gradX,MORPH_CLOSE,rectKernel)`\n- <7> `drawContours(tmp,cnts,-1,(0,0,255),2)`\n- <8> `matchTemplate(roi,digits[k],TM_CCOEFF)`\n\n以上参数来自职工组PDF任务要求。候选轮廓筛选和教学数据为本地演示实现，不是官方缺失资源包。完整代码演示通过不等同于题目自动评分或官方标准答案逐项验收。')]
    for i,c in enumerate(cells):
      c['id']=hashlib.sha1(f"worker-m3:{i}:{''.join(c['source'])}".encode()).hexdigest()[:8]
    path=RELEASE/'00_职工组模块三八个考点讲解.ipynb'
    path.write_text(json.dumps({'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.11.0'}},'nbformat':4,'nbformat_minor':5},ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    data=json.loads(MANIFEST.read_text(encoding='utf-8'))
    entry=next(e for e in data['releases'] if e.get('release_id')==RID)
    entry['notebooks']=['00_职工组模块三八个考点讲解.ipynb','模块三_银行卡号识别_职工版.ipynb']
    entry['checksum']=tree_checksum(str(RELEASE))
    entry['quality_gates']=[{'result':'UNVERIFIED','reason':'模块三完整讲解已执行并核对合成数据输出；留空练习未评分，职工组逐空教师审定/grader和真实Hub浏览器验收未完成。'}]
    if publish:
      entry['published']=True
      entry['approval_note']='User explicitly authorized worker-group course publication; all 3 modules are additive, old student releases and student homes are preserved.'
    MANIFEST.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f"updated {path.relative_to(ROOT)} publish={publish} checksum={entry['checksum']['value']}")

if __name__=='__main__':
  build('--publish' in sys.argv)
