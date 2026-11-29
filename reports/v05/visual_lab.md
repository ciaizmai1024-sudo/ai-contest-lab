# V0.5 图解课堂40实验验收（开发分支）

状态：40个实验ID、登录后路由和默认控制已在代码中实现；生产不含本次新增32个实验，本阶段不更新生产，等待完整功能测试。

## 实验分组

- Python/NumPy 8：数组shape、切片、axis、reshape、NaN、布尔筛选、argsort、简单CSV。
- Pandas 10：DataFrame、head/shape/info、loc/iloc、缺失统计、字符串数值转换、dropna、IQR、apply特征、map、one-hot。
- 可视化/机器学习6：直方图、箱线、交叉表、StandardScaler、train/test split（含分层）、随机森林概念票选/特征重要性示例。
- OpenCV8：BGR像素、灰度、ROI/resize、threshold、腐蚀膨胀、开闭礼帽、Sobel/连通区域框、模板匹配。
- PyTorch8：Tensor形状、ImageFolder/DataLoader、Conv2d真实互相关数值窗、Max/Avg池化、CNN shape/Linear维度、线性回归梯度一步、state_dict概念、标为模拟的新图预测。

## 代码/页面与限制

浏览器本地计算、参数输入无需服务器往返。结果用DOM/textContent渲染，不把学生文本作为HTML。学生输入不发送Portal。

语义边界：`viz-randomforest`的投票分数是教学示意，明确不是真实RF训练；代码面板给可运行sklearn参考。`torch-predict`分数明确是模拟值。Sobel实验目前是Sobel边缘+8邻域连通组件框，未实现轮廓层级/模板银行卡完整课程。ROI缩放示例选INTER_NEAREST以便观察；复杂插值、图片拖拽、逐帧Canvas/全屏步骤播放未做。

## 验证结果

- PASS：`tests.unit.test_visual_lab_catalog`检查路由ID与JS配置一致40个；Node DOM shim对40个UI用默认参数首次计算且修改首个控件触发结果重新计算（shim不等于真实浏览器）。
- PASS：`tests.unit.test_visual_lab_math`8项NumPy核心算法；`test_advanced_visual_lab_math`16项Pandas式表格/IQR/图表算法/标准化/分层划分/OpenCV/torch数值算法测试。
- PASS：`tools/visual_lab/check_numpy_parity.py`和`check_advanced_parity.py`在网络关闭、资源限额的学生镜像运行；JS结果对照真实NumPy 2.2.6、Pandas、Scikit-learn StandardScaler、OpenCV 4.12、PyTorch 2.14.1+cu130。覆盖IQR、BGR灰度、ROI nearest resize、threshold、morphology open/close/tophat、8连通组件、模板平方差、卷积、池化及尺度/梯度计算。
- PASS：隔离开发Portal HTTP 40条路由及四个本地JS资产均200。
- PASS：Playwright 1.55 + Chromium 140真实浏览器（非生产、临时账号）截图/交互检查：学生首页、教材目录、PDF阅读、40实验目录、Conv2d桌面交互前后结果变化、学生和教师mastery；390px材料/实验页无水平溢出。无JS pageerror/console error。截图见`reports/v05/screenshots/`，运行器`tests/browser/v05_ui_smoke.cjs`。
- NOT RUN：多种操作系统/字体的渲染、Firefox/Safari、模型真实训练的视觉演示、全屏投影步骤播放器；真人教学观察。

## 生产状态

生产Portal目前仍是上一已部署镜像（只有前8个NumPy实验）；上述32个新实验及看板尚未部署。按用户要求先完成剩余训练/判题/考试工作和回归后再统一部署。
