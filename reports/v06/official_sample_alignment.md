# V0.6 官方样题专项训练对齐（进行中）

## 权威依据与审计边界

本报告直接依据`references/学生组样题.pdf`（11页，SHA-256 `a2bed55d3176fd4b6a3a9e4aebcd12107824ade92e1c782b8d4c2398c1dd1113`）和`references/职工组样题.pdf`（8页，SHA-256 `3fe9a0d5e79622d5cc38c18f4993dd684f589f7eaa38f94ac69da870d58eaf25`）。旧教材、题库topic和课程名不作为考点依据。

学生组模块一PDF明确有13步、53个编号填空；职工组完整任务清单尚未逐题计数。53个官方空位已逐项链接到学生组官方样题Notebook中的cell ID/源码行（`reports/v06/student_module1_53_point_mapping.json`），但网页题目ID、变式和评分尚未链接。

现另生成`reports/v06/official_notebook_tier_matrix.json`，当前manifest全部220本Notebook的cell及题库285题均有v0.7.1评级记录；直接考点附官方point候选，扩展内容明确不计必修。用户已审核批准本轮等级；每题保留映射证据/来源。职工组独有题库目前为空，因此群组覆盖仍PARTIAL。Portal v0.7.1已部署评级筛选和官方点页，结构化进度见`official_sample_alignment_coverage.json`。

## 本轮P0：Day19预测接口

学生组样题第8页步骤13–14要求函数`predict_image(image_path, model)`只收图片路径和模型，返回类别索引；调用者再以`class_names[index]`映射名称。旧Day19生成器错误增加`class_names/device`形参、返回类别名称与最大logit，并将logit分数叫作confidence。

已修订`tools/courses/day19_pytorch_predict.py`，生成Day19 V2并在v0.7.1按新ID发布（原release保留）：

- 函数接口严格两个参数，设备从模型参数推断，返回Python整数索引。
- 文案明确logit不是置信概率，不用confidence命名。
- 调用示例按官方步骤分离“索引预测”和“类别名映射”。
- V2 release `published=true`、独立destination；旧release和已有学生文件不覆盖。

V2讲解及教师端函数名/参数/补全/错误修复/独立练习/限时答案在隔离Notebook镜像运行：8本均0 error。三个单测PASS，检查签名、返回值和PDF原文锚点。此验证不等于真实学生评分验收。

## 图表输出：MIME层已验证，浏览器层受阻

建立`tools/validate_notebook_image_mime.py`及隔离smoke Notebook，Matplotlib、Seaborn、OpenCV各实际输出有效PNG `image/png` MIME bundle。随后在一次性本地JupyterLab 4.6.6中用Playwright打开并逐格运行同一Notebook：三个浏览器`img`节点均`complete=true`、实际尺寸非零；截图`reports/v06/screenshots/official-mime-jupyterlab.png`。无CDN，容器已停止清理。这是本地smoke，不代表生产Hub验收。


## Matplotlib backend审计（尚待修复）

`tools/courses/audit_student_matplotlib_backends_v06.py`扫描published学生release找到65处`matplotlib.use('Agg')`，详见`reports/v06/matplotlib_backend_audit.json`。为不覆盖旧release，已在`official-sample-alignment` staging为涉及的11个release建立V2副本，消除所有Agg硬编码并在IPython交互时选择inline；生成层`tools/courses/nbkit.py`也将旧生成器Agg片段转为inline配置。自动测试可设置`MPLBACKEND=Agg AI_CONTEST_HEADLESS_TEST=1`跳过inline magic。本地验证Matplotlib/Seaborn/OpenCV教学Notebook输出PNG；Day06 headless Agg执行0 errors。11个V2 overlay在v0.7.1按独立destination发布，旧release未改；自动质量门保留UNVERIFIED。

## 专项题/下一步

Day01核心/选学拆分、Day05 40题草稿、Day06/07 18题草稿、Day09双流程、Day19接口修订和11个backend overlay已随v0.7.1以独立release发布。Day09的pct_change/rolling/cumsum/clip/to_datetime相关在线题按用户批准标为扩展，不进入默认必考筛选。Portal已用rating sidecar提供题级过滤和学生组Module1 53个编号/Notebook cell直达页；职工组专属题库为空并明确提示。新练习均无grader，质量门标UNVERIFIED。

本轮测试：host unit 149项（144 PASS、5因缺SQLAlchemy而SKIP）；本地JupyterLab 4.6.6 + Playwright三种图像均显示PASS；生成Notebook的Agg-free inline模式与Agg headless模式均做抽样执行。随后用户审核批准并发布v0.7.1：官方评级UI、53个Module1样题cell链接及15个add-only V2 release；`tools/publish_course --check` 38 published release/220 Notebook PASS。新练习无自动评分，质量门UNVERIFIED。仍未完成：职工组独有训练注册、Day09三套综合变式、OpenCV/PyTorch全参数映射、等价/错误答案验证、四人并发和生产学生端交互。旧release及学生既有文件未覆盖。
