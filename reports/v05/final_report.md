# V0.5 阶段性报告（未达到最终验收）

本报告记录当前真实进度，不代表任务书全部完成。现完成基线、题库知识索引、真实教材中心第一版、8个NumPy图解实验及隔离Portal服务测试；其它主要模块仍未完成。

## 已完成

- 同步到`de6b9af`基线；初始PostgreSQL自定义dump 115KiB、权限0600；未改生产DB。
- 知识注册表首版：97个题库topic确定性ID、285/285题覆盖，保留原qid；真实教材章节引用；未猜先修/样题/互动引用。
- 用户补充的两个学生版PDF：实际页数60、123；核对真实目录/物理页码，SHA入catalog。教师答案PDF被`.gitignore`忽略，不进学生库、dev镜像、Git。
- `/materials/`：登录后学生教材目录、原生PDF在线阅读和下载、页码跳转、目录、按账号ID命名空间分开的本浏览器上次打开页码/收藏、10份Notebook下载。页面代码已在隔离开发Portal HTTP验证。
- 10份Notebook共490 cell/240 code cells，现有Notebook镜像内离线、4GiB/2CPU/128pids条件下逐本执行，0个error outputs。此项不是NLTK所有语料分支覆盖证明。
- `/visual-lab/`第一批8个浏览器本地NumPy交互实验，纯JS算法测试与NumPy 2.2.6容器对照通过；尚未做浏览器HTTP/UI验收。
- 独立开发Compose只运行Postgres+Portal，独立数据库目录、secret、网络、卷和`ai-contest-portal:v05dev`镜像，课程树为`/tmp`副本；HTTP访问限制在localhost:18080。生产compose服务、数据库、Hub和学生目录没有参与该测试。

## 本轮验证

- PASS：`python3 -m unittest discover -s tests/unit -v`，73项。
- PASS：Jinja 22个模板解析；Portal/工具Python编译；四个JS模块语法检查。
- PASS：`python3 tools/visual_lab/check_numpy_parity.py`，NumPy 2.2.6对照shape、切片、axis、reshape、NaN、boolean filter、argsort。
- PASS：`python3 tools/materials/check_notebooks.py`，10/10 Notebook无error outputs。
- PASS：`tools/materials/check_http.py`，隔离dev匿名门控、教材目录、PDF reader页码、inline/download、Notebook下载和未知资源404。
- NOT RUN：真实浏览器截图/PDF Viewer、移动端视觉测试、旧V0.4集成套件、GPU Notebook、4人并发、判题及考试收卷。
- NOT RUN：DB备份restore演练；本轮没有schema迁移。

## 未完成

教师全站材料CRUD、跨设备阅读记录/收藏、封面/版本发布；余下32个互动实验；至少60个知识点×5级训练；安全执行判题worker；掌握模型/看板/针对性布置；独立考试目录/自动保存/幂等收卷；真实浏览器截图；四人端到端并发。细节看`acceptance_matrix.md`及各模块报告。

## 部署

生产更新NOT RUN，且刻意未热更新。当前新增代码只在`ai-contest-portal:v05dev`镜像里运行过，dev栈未包含Hub/nginx，也不代表整套V0.5验收。开发容器本轮测试后会停止；未删卷。完整功能验证后需另行安排分阶段上线和回滚。
