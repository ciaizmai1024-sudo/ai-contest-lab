# 模块一 Notebook题意清晰度审计（进行中）

状态：**PARTIAL**。根据当前published manifest，模块一包含Day00 V3、样题模块一和Day01–Day09，共 **63份Notebook**。工具逐份解析了63份Notebook JSON，统计Markdown/code单元、代码空位和编号提示行；逐本机器结果见 `reports/v06/module1_notebook_inventory.json`。结构统计不是逐题教学审校，不意味着所有题意、前置知识和答案均已人工验证。

## 已定位并修正的示例：Day05参数填空第1题

原题只说“用 lambda 生成新列 size”，没有告诉学生大额、小额的金额界限。已在**未发布、独立的staging副本**明确：数量乘单价得到金额，金额大于或等于200为“大额”，小于200为“小额”；金额200和199的边界示例帮助理解。没有改变旧题答案或原学生文件。

同一副本在 `04_参数填空.ipynb` 前加入用**不同阈值60**解释 `apply`/`lambda` 的小例子，并细化其余5道参数题；同时改进 `03_函数名填空.ipynb` 的5处提示、`05_完整代码补全.ipynb` 的对应分类题、`07_独立实训.ipynb` 的合同映射/分段边界、`08_限时测试.ipynb` 的金额和渠道规则。`07` 内容仍是填空，因此在副本中明确标为引导式实训。原练习可执行代码行、数据和空位保留，验证见 `tests/unit/test_module1_clarity.py`。

修订位置：`staging/v06/module1-clarity/day05-feature-engineering-v2/`。这是完整Day05的**副本**：讲解Notebook增加分组汇总、计数及即时练习；五份练习/测试Notebook仅对部分题目补充规则。错误修复Notebook和其他题目仍需逐题审核，不能称整日课程已全面完成。尚未发布到生产，不会覆盖已发给学生的旧文件，也没有替换manifest。

## 已知前置缺口与后续审校

- Day01实训涉及 `genfromtxt`、`delimiter`、`skip_header`、`nan_to_num` 和负步长切片，旧讲解没有完整解释。已在独立副本 `staging/v06/module1-clarity/day01-numpy-v2/01_知识点讲解.ipynb` 补充这些前置知识、示例和即时思考；原讲解单元与旧练习未改变，参考答案与其他4本Notebook仍待逐题审核。
- Day05 staging讲解已补 `groupby` 与 `value_counts` 的入门示例和即时理解题；还需逐点核对其他API及参数讲解是否充分。
- 其余Day00、样题和Day01–Day09所有Notebook虽已结构解析，**逐题人工审校、未讲先练API核对、具体规则/边界及按知识点循序渐进重写均未完成**。
- Day05副本尚无新版本manifest、教师审定质量门或自动评分规则。避免公开仓库或学生目录泄露教师答案和隐藏测试。

## 测试

- PASS：`python3 -m unittest tests.unit.test_module1_clarity -v`，3项：扫描范围、Day05练习代码行不变、Day01原讲解单元保留及拒绝覆盖已有staging目录。
- PASS：在无网络Notebook镜像中实际执行Pandas边界验证，金额199、200、201依次得到“小额、大额、大额”。这是规则边界测试，不代表所有题目的参考答案或整本Notebook已执行验收。
- PASS：Day05 staging讲解Notebook在无网络、1 CPU/1 GiB的Notebook镜像中干净内核执行，18个cell、0 error output。
- PASS：Day01 staging讲解在无网络Notebook镜像干净内核执行，27个单元、0 error output；这不表示其练习或参考答案已全部执行。
- PASS：host完整unit **124项，119 PASS、5 SKIP**（宿主缺SQLAlchemy）。
- NOT RUN：零基础学生试读、所有模块一Notebook逐题教研审核、完整参考答案运行、浏览器交互和生产发布。
