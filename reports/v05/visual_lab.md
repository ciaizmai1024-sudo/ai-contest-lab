# 交互式图解课堂状态（第一批）

状态：PARTIAL。新增8个可操作的浏览器本地实验，全部为NumPy基础；远低于最终要求40个。入口代码为 `portal/app/routers/visual_lab.py`、`portal/app/templates/visual_lab.html`、`portal/app/static/visual-lab/numpy-{core,ui}.js`。页面在登录后才允许访问，参数计算在浏览器完成、不提交学生输入给Portal；二维数组/向量用色块表格显示，True/False与结果色彩区分，错误消息写入textContent避免把输入作为HTML解释。

| 实验ID | 控件/结果 |
|---|---|
| `numpy-array-shape` | 行列数变化；网格数据、shape、ndim、size |
| `numpy-slicing` | start/stop/step；索引与保留值，左闭右开及负step |
| `numpy-axis` | 生成成绩矩阵、axis 0/1、sum/mean/max |
| `numpy-reshape` | 目标行列数；元素数不等时显示错误 |
| `numpy-nan` | 输入数字/NaN；count、sum/nansum、mean/nanmean |
| `numpy-boolean` | 成绩及及格线；Boolean mask与筛选值 |
| `numpy-argsort` | 数据、升降序；索引序列与排序结果 |
| `numpy-csv` | 文本、单字符delimiter、skip header；支持引号与双引号转义（不支持跨行quoted field） |

## 验证

- PASS：`python3 -m unittest tests.unit.test_visual_lab_math -v`，8项纯JS函数测试（Node.js执行）。覆盖shape、Python切片边界、axis、reshape校验、NaN、布尔筛选、argsort、CSV引号/delimiter。
- PASS：`node --check` 两个JS文件。
- PASS：`python3 tools/visual_lab/check_numpy_parity.py`。通过现有Notebook镜像在 `--network none`、1GiB内存、1 CPU、64 pids限制下，将JS结果和NumPy 2.2.6结果逐项比较：shape、slice、axis=0/1、reshape、NaN聚合、布尔筛选、argsort。只运行一次临时容器，没有更改Compose或持久卷。
- PASS：隔离dev登录后首页/8个实验路由与JS/CSS资产HTTP 200；生产管理员只读HTTP验证同一批8路由及资产200。
- NOT RUN：真实桌面/手机浏览器控件操作与截图；完整浏览器DOM行为尚未自动化验证。CSV超复杂格式不在演示范围。
- 未实现：其余32实验（Pandas10、可视化/ML6、OpenCV8、PyTorch8、另4项具体清单见任务书）、全屏/步骤播放、真实图像资源实验及练习关联。
