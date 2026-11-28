"""题库 · OpenCV 50题 (Day10-Day13)。图像均由NumPy/cv2自包含生成。"""
from common import PRE, q

Q = [
# 图像读取与数组属性 (8)
q("cv-01",10,"OpenCV/图像属性","output",PRE+"""
img=np.zeros((40,60,3),dtype=np.uint8)
print(img.shape)""","(40, 60, 3)",why="shape顺序为高、宽、通道"),
q("cv-02",10,"OpenCV/图像属性","blank",PRE+"""
img=np.zeros((12,18,3),dtype=np.uint8)
print(img.____)""","dtype",expected="uint8",accepted=["dtype"],why="常见图像像素类型为uint8"),
q("cv-03",10,"OpenCV/图像属性","output",PRE+"""
img=np.zeros((5,7,3),dtype=np.uint8);img[2,3]=(10,20,30)
print(img[2,3].tolist())""","[10, 20, 30]",why="彩色数组索引是[行,列]"),
q("cv-04",10,"OpenCV/图像读取","blank",PRE+"""
import cv2
img=np.zeros((16,20,3),dtype=np.uint8)
encoded=cv2.imencode('.png',img)[1]
read=cv2.____(encoded,cv2.IMREAD_COLOR)
print(read.shape)""","imdecode",expected="(16, 20, 3)",accepted=["imdecode"],why="imdecode从编码数据读回图像"),
q("cv-05",10,"OpenCV/图像读取","output",PRE+"""
import cv2
img=np.zeros((9,11),dtype=np.uint8)
ok,data=cv2.imencode('.png',img)
print(ok, data.size>0)""","True True",why="imencode编码图片，不必依赖文件路径"),
q("cv-06",10,"OpenCV/图像属性","blank",PRE+"""
img=np.zeros((12,13,3),dtype=np.uint8)
print(img.____)""","ndim",expected="3",accepted=["ndim"],why="彩色图是三维数组"),
q("cv-07",10,"OpenCV/图像属性","output",PRE+"""
img=np.zeros((20,30,3),dtype=np.uint8)
roi=img[4:10,5:17]
print(roi.shape)""","(6, 12, 3)",why="ROI切片不包含右端点"),
q("cv-08",10,"OpenCV/图像读取","blank",PRE+"""
import cv2
img=np.zeros((8,10),dtype=np.uint8)
buf=cv2.imencode('.png',img)[1]
read=cv2.imdecode(buf,cv2.IMREAD_GRAYSCALE)
print(read.____ == img.shape)""","shape",expected="True",accepted=["shape"],why="读图失败时imread/imdecode会返回None"),
# 灰度、颜色空间、ROI、resize (8)
q("cv-09",10,"OpenCV/颜色空间","output",PRE+"""
import cv2
bgr=np.array([[[0,0,255]]],dtype=np.uint8)
rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
print(rgb[0,0].tolist())""","[255, 0, 0]",why="BGR红色通道次序转换为RGB"),
q("cv-10",10,"OpenCV/灰度","output",PRE+"""
import cv2
bgr=np.array([[[0,0,255]]],dtype=np.uint8)
g=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
print(int(g[0,0]))""","76",why="OpenCV按加权亮度转换灰度"),
q("cv-11",10,"OpenCV/颜色空间","blank",PRE+"""
import cv2
bgr=np.zeros((5,7,3),dtype=np.uint8)
rgb=cv2.cvtColor(bgr,cv2.____)
print(rgb.shape)""","COLOR_BGR2RGB",expected="(5, 7, 3)",accepted=["COLOR_BGR2RGB"],why="颜色转换码需与源通道次序匹配"),
q("cv-12",10,"OpenCV/resize","blank",PRE+"""
import cv2
img=np.zeros((20,30,3),dtype=np.uint8)
small=cv2.resize(img,(____))
print(small.shape)""","12, 8",expected="(8, 12, 3)",accepted=["12, 8","(12, 8)"],why="resize参数是(宽,高)"),
q("cv-13",10,"OpenCV/ROI","blank",PRE+"""
img=np.zeros((40,60),dtype=np.uint8)
roi=img[____]
print(roi.shape)""","5:15, 8:28",expected="(10, 20)",accepted=["5:15, 8:28"],why="二维ROI切片先y后x"),
q("cv-14",10,"OpenCV/颜色空间","output",PRE+"""
import cv2
bgr=np.zeros((3,4,3),dtype=np.uint8)
gray=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
print(gray.ndim,gray.shape)""","2 (3, 4)",why="灰度图没有通道维"),
q("cv-15",10,"OpenCV/通道","output",PRE+"""
img=np.zeros((4,5,3),dtype=np.uint8);img[:,:,1]=100
print(int(img[:,:,1].mean()))""","100",why="第三个索引选通道"),
q("cv-16",10,"OpenCV/resize","output",PRE+"""
import cv2
img=np.zeros((20,30),dtype=np.uint8)
r=cv2.resize(img,(15,10))
print(r.shape)""","(10, 15)",why="输出数组shape按高宽排列"),
# 二值化 (6)
q("cv-17",11,"OpenCV/threshold","blank",PRE+"""
import cv2
src=np.array([[0,100,200]],dtype=np.uint8)
_,dst=cv2.threshold(src,127,255,cv2.____)
print(dst.tolist())""","THRESH_BINARY",expected="[[0, 0, 255]]",accepted=["THRESH_BINARY"],why="大于阈值置为maxval"),
q("cv-18",11,"OpenCV/threshold","output",PRE+"""
import cv2
src=np.array([[0,100,200]],dtype=np.uint8)
_,dst=cv2.threshold(src,127,255,cv2.THRESH_BINARY_INV)
print(dst.tolist())""","[[255, 255, 0]]",why="反二值化反转高低区域"),
q("cv-19",11,"OpenCV/threshold","blank",PRE+"""
import cv2
src=np.array([[0,100,200]],dtype=np.uint8)
ret,dst=cv2.threshold(src,____,255,cv2.THRESH_BINARY)
print(int(ret),dst.tolist())""","127",expected="127 [[0, 0, 255]]",accepted=["127"],why="threshold返回实际阈值和输出图"),
q("cv-20",11,"OpenCV/threshold","output",PRE+"""
import cv2
src=np.array([[0,0,255,255]],dtype=np.uint8)
_,dst=cv2.threshold(src,100,255,cv2.THRESH_BINARY)
print(int(cv2.countNonZero(dst)))""","2",why="统计非零像素数量"),
q("cv-21",11,"OpenCV/threshold","blank",PRE+"""
import cv2,numpy as np
src=np.array([[0,40,220,255]],dtype=np.uint8)
ret,dst=cv2.threshold(src,0,255,cv2.THRESH_BINARY | cv2.____)
print(int(ret),dst.shape)""","THRESH_OTSU",expected="40 (1, 4)",accepted=["THRESH_OTSU"],why="OTSU从直方图估计阈值"),
q("cv-22",11,"OpenCV/threshold","output",PRE+"""
import cv2
src=np.array([[1,2,3]],dtype=np.uint8)
ret,dst=cv2.threshold(src,2,9,cv2.THRESH_BINARY)
print(dst.tolist())""","[[0, 0, 9]]",why="阈值比较是严格大于"),
# 形态学 (10)
q("cv-23",11,"OpenCV/morphology","output",PRE+"""
import cv2,numpy as np
img=np.zeros((15,15),np.uint8);img[4:11,4:11]=255
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
print(int(cv2.countNonZero(cv2.erode(img,k))) < int(cv2.countNonZero(img)))""","True",why="腐蚀缩小白色前景"),
q("cv-24",11,"OpenCV/morphology","blank",PRE+"""
import cv2,numpy as np
img=np.zeros((15,15),np.uint8);img[6:9,6:9]=255
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
out=cv2.____(img,k)
print(int(cv2.countNonZero(out)) > int(cv2.countNonZero(img)))""","dilate",expected="True",accepted=["dilate"],why="膨胀扩大白色前景"),
q("cv-25",11,"OpenCV/morphology","blank",PRE+"""
import cv2,numpy as np
img=np.zeros((30,30),np.uint8);img[10:20,10:20]=255;img[2,2]=255
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
out=cv2.morphologyEx(img,____,k)
print(int(out[2,2]),int(out[15,15]))""","cv2.MORPH_OPEN",expected="0 255",accepted=["cv2.MORPH_OPEN"],why="开运算去除小白噪点"),
q("cv-26",11,"OpenCV/morphology","blank",PRE+"""
import cv2,numpy as np
img=np.full((20,20),255,np.uint8);img[9:11,9:11]=0
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
out=cv2.morphologyEx(img,____,k)
print(int(out[9,9]))""","cv2.MORPH_CLOSE",expected="255",accepted=["cv2.MORPH_CLOSE"],why="闭运算填补小黑孔洞"),
q("cv-27",11,"OpenCV/morphology","output",PRE+"""
import cv2,numpy as np
k=cv2.getStructuringElement(cv2.MORPH_RECT,(5,3))
print(k.shape)""","(3, 5)",why="kernel参数宽高，数组shape高宽"),
q("cv-28",11,"OpenCV/morphology","blank",PRE+"""
import cv2,numpy as np
img=np.zeros((12,12),np.uint8);img[4:8,4:8]=255
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
out=cv2.erode(img,k,iterations=____)
print(int(cv2.countNonZero(out)) < 16)""","1",expected="True",accepted=["1"],why="iterations控制重复腐蚀次数"),
q("cv-29",11,"OpenCV/morphology","output",PRE+"""
import cv2,numpy as np
img=np.zeros((10,10),np.uint8);img[3:7,3:7]=255
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
t=cv2.morphologyEx(img,cv2.MORPH_TOPHAT,k)
print(t.shape,t.dtype)""","(10, 10) uint8",why="Top-hat输出与输入同shape"),
q("cv-30",11,"OpenCV/morphology","output",PRE+"""
import cv2,numpy as np
img=np.full((10,10),200,np.uint8);img[4:6,4:6]=100
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
b=cv2.morphologyEx(img,cv2.MORPH_BLACKHAT,k)
print(int(b.max())>0)""","True",why="Black-hat突出暗小目标"),
q("cv-31",11,"OpenCV/morphology","blank",PRE+"""
import cv2,numpy as np
img=np.zeros((20,20),np.uint8);img[5:15,5:15]=255
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
opened=cv2.morphologyEx(img,____,k)
print(opened.shape)""","cv2.MORPH_OPEN",expected="(20, 20)",accepted=["cv2.MORPH_OPEN"],why="morphologyEx第二参数是操作码"),
q("cv-32",11,"OpenCV/morphology","output",PRE+"""
import cv2,numpy as np
img=np.zeros((12,12),np.uint8);img[4:8,4:8]=255
k=cv2.getStructuringElement(cv2.MORPH_RECT,(3,3))
print(cv2.dilate(img,k).dtype)""","uint8",why="形态学操作保留图像类型"),
# Sobel与梯度 (5)
q("cv-33",11,"OpenCV/Sobel","blank",PRE+"""
import cv2,numpy as np
img=np.tile(np.arange(20,dtype=np.uint8),(10,1))
gx=cv2.Sobel(img,____,1,0,ksize=3)
print(str(gx.dtype))""","cv2.CV_32F",expected="float32",accepted=["cv2.CV_32F"],why="CV_32F可保留有符号梯度"),
q("cv-34",11,"OpenCV/Sobel","output",PRE+"""
import cv2,numpy as np
img=np.tile(np.arange(20,dtype=np.uint8),(10,1))
gx=cv2.Sobel(img,cv2.CV_32F,1,0,ksize=3)
print(int(np.count_nonzero(np.abs(gx)))>0)""","True",why="dx=1计算x方向变化"),
q("cv-35",11,"OpenCV/Sobel","blank",PRE+"""
import cv2,numpy as np
img=np.tile(np.arange(20,dtype=np.uint8),(10,1))
dy=____
gx=cv2.Sobel(img,cv2.CV_32F,0,dy,ksize=3)
print(int(np.count_nonzero(gx)))""","1",expected="0",accepted=["1"],why="dy方向导数对水平方向渐变为零"),
q("cv-36",11,"OpenCV/Sobel","blank",PRE+"""
import cv2,numpy as np
img=np.tile(np.arange(20,dtype=np.uint8),(10,1))
g=cv2.Sobel(img,cv2.CV_32F,1,0,ksize=____)
print(g.shape)""","-1",expected="(10, 20)",accepted=["-1"],why="ksize=-1选择Scharr算子"),
q("cv-37",11,"OpenCV/Sobel","output",PRE+"""
import cv2,numpy as np
x=np.array([[-10.0,0,10]],dtype=np.float32)
y=cv2.convertScaleAbs(x)
print(y.tolist(),str(y.dtype))""","[[10, 0, 10]] uint8",why="convertScaleAbs取绝对值并转uint8"),
# 轮廓检测 (7)
q("cv-38",12,"OpenCV/轮廓","output",PRE+"""
import cv2,numpy as np
bw=np.zeros((40,50),np.uint8);cv2.rectangle(bw,(5,5),(15,20),255,-1);cv2.rectangle(bw,(30,5),(40,20),255,-1)
cs=cv2.findContours(bw.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
print(len(cs))""","2",why="两个分离的白色区域对应两个外轮廓"),
q("cv-39",12,"OpenCV/轮廓","blank",PRE+"""
import cv2,numpy as np
bw=np.zeros((30,40),np.uint8);cv2.rectangle(bw,(7,5),(20,18),255,-1)
c=cv2.findContours(bw.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0][0]
print(cv2.____(c))""","boundingRect",expected="(7, 5, 14, 14)",accepted=["boundingRect"],why="boundingRect返回x,y,w,h"),
q("cv-40",12,"OpenCV/轮廓","output",PRE+"""
import cv2,numpy as np
bw=np.zeros((30,40),np.uint8);cv2.rectangle(bw,(7,5),(20,18),255,-1)
c=cv2.findContours(bw.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0][0]
x,y,w,h=cv2.boundingRect(c)
print(bw[y:y+h,x:x+w].shape)""","(14, 14)",why="ROI切片顺序是行y再列x"),
q("cv-41",12,"OpenCV/轮廓","blank",PRE+"""
import cv2,numpy as np
bw=np.zeros((30,40),np.uint8);cv2.rectangle(bw,(7,5),(20,18),255,-1)
cs=cv2.findContours(bw.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
out=cv2.cvtColor(bw,cv2.COLOR_GRAY2BGR)
cv2.____(out,cs,-1,(0,255,0),1)
print(out.shape)""","drawContours",expected="(30, 40, 3)",accepted=["drawContours"],why="轮廓绘制到副本上"),
q("cv-42",12,"OpenCV/轮廓","output",PRE+"""
import cv2,numpy as np
bw=np.zeros((40,60),np.uint8);cv2.rectangle(bw,(30,5),(40,20),255,-1);cv2.rectangle(bw,(5,5),(15,20),255,-1)
cs=cv2.findContours(bw.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
xs=sorted(cv2.boundingRect(c)[0] for c in cs)
print(xs)""","[5, 30]",why="轮廓检测返回顺序不固定，按x排序"),
q("cv-43",12,"OpenCV/轮廓","blank",PRE+"""
import cv2,numpy as np
bw=np.zeros((30,40),np.uint8);cv2.rectangle(bw,(5,5),(20,20),255,-1)
c=cv2.findContours(bw.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0][0]
out=cv2.cvtColor(bw,cv2.COLOR_GRAY2BGR)
cv2.rectangle(out,(5,5),(20,20),(0,0,255),____)
print(out[5,5].tolist())""","1",expected="[0, 0, 255]",accepted=["1"],why="厚度正数画边框，负数填充"),
q("cv-44",12,"OpenCV/轮廓","blank",PRE+"""
import cv2,numpy as np
bw=np.zeros((20,20),np.uint8);cv2.rectangle(bw,(4,4),(10,10),255,-1)
cs=cv2.findContours(bw.copy(),____,cv2.CHAIN_APPROX_SIMPLE)[0]
print(len(cs))""","cv2.RETR_EXTERNAL",expected="1",accepted=["cv2.RETR_EXTERNAL"],why="RETR_EXTERNAL只提取最外层轮廓"),
# 模板匹配 (6)
q("cv-45",12,"OpenCV/模板匹配","output",PRE+"""
import cv2,numpy as np
img=np.zeros((40,50),np.uint8);t=np.zeros((8,8),np.uint8);cv2.circle(t,(4,4),2,255,-1);img[12:20,21:29]=t
r=cv2.matchTemplate(img,t,cv2.TM_CCOEFF_NORMED)
print(cv2.minMaxLoc(r)[3])""","(21, 12)",why="minMaxLoc第四个返回值是最大值位置"),
q("cv-46",12,"OpenCV/模板匹配","blank",PRE+"""
import cv2,numpy as np
img=np.zeros((40,50),np.uint8);t=np.zeros((8,8),np.uint8);cv2.circle(t,(4,4),2,255,-1);img[12:20,21:29]=t
r=cv2.____(img,t,cv2.TM_CCOEFF_NORMED)
print(r.shape)""","matchTemplate",expected="(33, 43)",accepted=["matchTemplate"],why="模板匹配返回滑动窗口的响应图"),
q("cv-47",12,"OpenCV/模板匹配","output",PRE+"""
import cv2,numpy as np
r=np.array([[0.2,0.9,0.4]],np.float32)
_,maxv,_,loc=cv2.minMaxLoc(r)
print(loc,round(maxv,1))""","(1, 0) 0.9",why="相关系数方法取最大值位置"),
q("cv-48",12,"OpenCV/模板匹配","output",PRE+"""
import cv2,numpy as np
r=np.array([[0.1,0.8]],np.float32)
minv,maxv,minloc,maxloc=cv2.minMaxLoc(r)
print(minloc,maxloc)""","(0, 0) (1, 0)",why="minLoc和maxLoc是不同返回项"),
q("cv-49",12,"OpenCV/模板匹配","blank",PRE+"""
import cv2,numpy as np
img=np.zeros((30,40),np.uint8);t=np.zeros((6,6),np.uint8);cv2.rectangle(t,(1,1),(4,4),255,-1);img[8:14,15:21]=t
r=cv2.matchTemplate(img,t,cv2.TM_SQDIFF_NORMED)
_,_,loc,_=cv2.____(r)
print(loc)""","minMaxLoc",expected="(15, 8)",accepted=["minMaxLoc"],why="SQDIFF方法取最小值位置"),
q("cv-50",12,"OpenCV/模板匹配","output",PRE+"""
import cv2,numpy as np
img=np.zeros((20,30),np.uint8);t=np.zeros((5,7),np.uint8)
r=cv2.matchTemplate(img,t,cv2.TM_CCOEFF_NORMED)
print(r.shape)""","(16, 24)",why="响应图尺寸是(H-h+1,W-w+1)"),
]
