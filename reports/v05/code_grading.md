# Notebook自动评卷与代码判题当前状态

状态：PARTIAL。开发分支已运行独立自动扫描/AST评卷worker，Day01 4份Notebook可自动评分；完整执行型判题仍BLOCKED/NOT IMPLEMENTED。在线专项练习的严格字符串判分也已在代码分支测试；按用户保持生产不变的要求，这两项改动尚未部署生产。

## 已有能力

1. 现有在线专项练习 `/practice/` 按用户补充要求改为严格accepted-string匹配：标点、前后/内部空格均需完全一致；仅把HTTP表单CRLF行尾统一成LF，不strip也不压缩空白。输出与填空均使用严格对照。
2. Notebook Day01私有rubric使用AST assignment/statement结构比较，只作用在该Notebook评分worker，不改变在线专项练习的严格判分。AST只parse，不执行；practice和Notebook评分逻辑分开。
3. 独立`notebook_grader` Compose服务读PostgreSQL任务队列、只读挂载个人work目录与课程树、worker-only只读私有rubric、写入单独grading snapshot volume。**Portal无Docker socket，grader worker无Docker socket，Portal不执行学生代码**。
4. 当前Day01私有rubric：03代码填空9题、05错误修复5题、06独立实训5题、07限时测试6题，合计25题/30分；只有AST结构/fragment比较，不运行题目代码。
5. ID/marker定位Notebook题，cell序号不参与定位；文件变动稳定1秒再取snapshot；文件sha与code-content hash分别记录（忽略execution_count/outputs）；相同学生+Notebook+release/rubric版本+代码hash唯一任务。题目定位歧义进manual_review。
6. 所有私有expected sources位于gitignored `teacher_resources/grading/`，不进curriculum学生资料、Hub单用户容器、Portal镜像build context或git。学生可见registry不含expected code。

## 已真实测试

- 4个Day01评分Notebook文件定义从当前课程源template SHA读取，登记映射至topic IDs。
- 隔离Postgres/Portal/Worker评分器中，合成v05day01测试用户home里放入完整正确的`03_代码填空.ipynb`，点击立即评卷→9/9；把其中一项源码改错→8/9；改回→9/9。
- 通过JupyterHub SSO启动该测试学生Notebook，并用Jupyter Contents API GET/PUT访问同一DockerSpawner个人home里的文件；改变代码保存后worker重新读取同一路径、按code hash新建任务并评分，saved output不能提升成绩。
- 学生页显示单题feedback但不显示expected expression；教师可读最近题目结果、按ID下载只读快照；student访问教师日报/快照403。
- 自动发现代码只对metadata中4个允许项检查；其他课程文件不扫描、不执行。定时扫描默认5分钟；学生立即请求scan路径worker轮询约3秒。
- `tests.unit.test_notebook_grader`5项在Portal依赖镜像运行PASS；AST题库兼容、异常锚点人工复核、代码hash忽略outputs、重复保存不重复job、改代码产生新快照、快照0440、symlink拒绝、worker running超时后重试。

## 重要限制

- 任务书执行判题的函数运行/expected outputs/hidden data tests尚未实现；Day01当前分数仅检查AST片段，不能证明Notebook可执行、结果正确或无硬编码。
- 没有NumPy/Pandas/Matplotlib/OpenCV/PyTorch真实执行评判，没有timeout/memory/pids暴力执行测试，没有复杂类型/绘图/模型输出评判。
- worker虽然单独容器资源限额，但不执行学生Python；后续实现真正execution grader必须由独立受限runner容器执行且与隐藏测试分开，不能在Portal或当前worker用`exec`补齐。运行代码的测试容器不得挂学生完整home、Docker socket、DB凭据或grader secrets。
- 目前rubric只支持Day01 4/132门课Notebook（3.03%），见`notebook_coverage.md`；其余课程显示未支持，不伪装成评卷0分。
