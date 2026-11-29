"""Local, browser-computed visualization lessons. No student code is sent to Portal."""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

EXPERIMENTS = [
    ("numpy-array-shape", "数组与 shape", "把座位按排和列排好；shape描述每个方向有多少个位置。", "NumPy"),
    ("numpy-slicing", "索引与切片", "座位编号从0开始；切片包含start、不包含stop。", "NumPy"),
    ("numpy-axis", "二维数组与 axis", "axis=0沿行方向压缩，留下每列结果；axis=1留下每行结果。", "NumPy"),
    ("numpy-reshape", "reshape 与 flatten", "只改变摆放形状，元素总数和按行顺序不变。", "NumPy"),
    ("numpy-nan", "缺失值 NaN", "NaN表示数值缺失；普通mean会传播NaN，nanmean跳过缺失值。", "NumPy"),
    ("numpy-boolean", "布尔筛选", "像按分数线筛选学生：条件为True的值保留。", "NumPy"),
    ("numpy-argsort", "argsort 排名", "先得到排序后的座位索引，再按索引取出对应成绩。", "NumPy"),
    ("numpy-csv", "读取简单CSV", "把分隔文本逐行拆成表格；真实复杂CSV建议用Pandas read_csv。", "NumPy"),
    ("pandas-frame", "DataFrame结构", "DataFrame像带行列标题的成绩表，每列可有不同数据类型。", "Pandas"),
    ("pandas-head-info", "head、shape与info", "先看前几行，再检查表格大小、非空数量和每列类型。", "Pandas"),
    ("pandas-loc-iloc", "loc与iloc", "loc按行标签找记录；iloc按从0开始的位置找记录。", "Pandas"),
    ("pandas-missing", "缺失值统计", "按列统计空缺单元格，先发现问题再决定如何处理。", "Pandas"),
    ("pandas-convert", "replace与to_numeric", "先清理占位文字，再转换为数值；转换失败应标成缺失。", "Pandas"),
    ("pandas-drop", "dropna删除行/列", "根据任务要求删含缺失的行或列，并检查保留的数据。", "Pandas"),
    ("pandas-iqr", "四分位数与IQR", "用中间一半数据估算正常范围，再用1.5×IQR画警戒线。", "Pandas"),
    ("pandas-apply", "apply与特征工程", "把同一条加工规则应用到每一行，生成可供模型使用的新特征。", "Pandas"),
    ("pandas-map", "map标签转换", "按对照表将类别文字转成数字标签。", "Pandas"),
    ("pandas-onehot", "get_dummies独热编码", "每种类别对应一个开关列，每行点亮所属类别。", "Pandas"),
    ("viz-histogram", "直方图与分箱", "直方图数每个分数区间有多少人；修改bins看分组变化。", "可视化与机器学习"),
    ("viz-box", "箱线图五数概括", "箱体显示四分位数，中线是中位数，须和离群点帮助比较。", "可视化与机器学习"),
    ("viz-crosstab", "交叉表与比例", "比较类别交叉后的数量或行内占比，读懂normalize。", "可视化与机器学习"),
    ("viz-scaler", "StandardScaler标准化", "减均值、除标准差；标准化器只在训练集fit以防数据泄漏。", "可视化与机器学习"),
    ("viz-split", "train_test_split分组", "训练集用于学习、测试集用于检查；分层抽样保持类别比例。", "可视化与机器学习"),
    ("viz-randomforest", "随机森林与特征重要性", "多棵树综合投票；屏幕数值是原理示意，不是模型训练结果。", "可视化与机器学习"),
    ("cv-pixel", "像素与RGB/BGR", "像素是颜色数字格；OpenCV读取彩色图时通常使用BGR顺序。", "OpenCV"),
    ("cv-gray", "BGR转灰度", "三通道按权重合成亮度，灰度图变成二维数字矩阵。", "OpenCV"),
    ("cv-roi-resize", "ROI区域与resize", "先选矩形区域再缩放；指定插值方式能解释像素如何复制。", "OpenCV"),
    ("cv-threshold", "threshold二值化", "设像素及格线，大于阈值变白；也可切换反向模式。", "OpenCV"),
    ("cv-morphology", "腐蚀与膨胀", "腐蚀缩小白色前景，膨胀加粗；改变结构元素尺寸。", "OpenCV"),
    ("cv-morph-ops", "开运算、闭运算与礼帽", "开运算去小噪点，闭运算补缺口，礼帽提取细亮点。", "OpenCV"),
    ("cv-sobel-components", "Sobel与连通区域定位", "Sobel检测亮度变化；本实验用8邻域连通区域演示外接框。", "OpenCV"),
    ("cv-template", "模板匹配", "滑动模板比较局部差异；TM_SQDIFF分值越低越相似。", "OpenCV"),
    ("torch-tensor", "Tensor与形状", "N、C、H、W描述一批彩色图片，常见布局为NCHW。", "PyTorch"),
    ("torch-imagefolder", "ImageFolder与DataLoader", "类别文件夹名成为标签，DataLoader按批次发给模型。", "PyTorch"),
    ("torch-conv", "Conv2d卷积窗口", "小窗口逐格移动，对应元素相乘后求和；PyTorch采用互相关计算。", "PyTorch"),
    ("torch-pool", "MaxPool2d与平均池化", "每个小组取最高值或平均值，观察输出矩阵缩小。", "PyTorch"),
    ("torch-cnn-shape", "CNN形状与Linear", "逐层计算特征图尺寸，展平长度必须匹配Linear输入。", "PyTorch"),
    ("torch-train-step", "训练五步与梯度更新", "预测、损失、清梯度、反向传播、更新参数。", "PyTorch"),
    ("torch-save-load", "保存与加载state_dict", "state_dict保存模型参数，不包含原始训练图片。", "PyTorch"),
    ("torch-predict", "新图片预测流程", "图片预处理、增加batch维、推理并argmax；得分明确标为模拟。", "PyTorch"),
]


def create_router(current_user, render):
    router = APIRouter()

    @router.get("/visual-lab/", response_class=HTMLResponse)
    def visual_lab_home(request: Request, user=Depends(current_user)):
        if user is None:
            return RedirectResponse("/?next=/visual-lab/", status_code=303)
        return render(request, "visual_lab.html", user=user, experiments=EXPERIMENTS, selected=None)

    @router.get("/visual-lab/{experiment_id}", response_class=HTMLResponse)
    def visual_lab_experiment(experiment_id: str, request: Request, user=Depends(current_user)):
        if user is None:
            return RedirectResponse("/?next=/visual-lab/", status_code=303)
        selected = next((e for e in EXPERIMENTS if e[0] == experiment_id), None)
        if selected is None:
            raise HTTPException(status_code=404)
        return render(request, "visual_lab.html", user=user, experiments=EXPERIMENTS, selected=selected)

    return router
