# 电子教材中心状态（第一批已实现）

状态：PARTIAL（学生基本阅读/下载已部署）。`/materials/`于2026-11-29随Portal镜像更新部署；production经管理员只读会话验证reader、下载和Notebook入口。教师答案PDF被`.gitignore`保护，未进入catalog或Git提交。教材文件来自用户新增的`references/`目录；只把学生版复制到`curriculum/materials/`。

## 真实资产与页码

| 目录名 | PDF实际页数 | 正文/目录说明 | 校验 |
|---|---:|---|---|
| 人工智能竞赛零基础图解速训手册 | 60 | 封面1页、使用指南/目录1页，主题正文起于PDF第3页；8个主题区间以实际PDF页码登记。 | `pdfinfo` 60页；SHA256 `dd072d01344314f7bfb14dc6955a226224779217dca0913a63433587483990e1` |
| Python人工智能职业技能竞赛实战教程（学生版） | 123 | 120个正文逻辑页+封面/目录/使用说明3页；逻辑001–120对应PDF物理4–123页；10章页码来自教材真实目录。NLTK第10章标作职工组扩展。 | `pdfinfo` 123页；SHA256 `e3e58135634bd030f508083aca5b9ea6291a5b308313b844bf4f932df9ac7545` |

目录范围通过PDF文字提取复核；阅读器控件标明PDF物理页，进阶教程另展示正文逻辑页码。两个文件均有大小/SHA固定检查；缺失或更改会拒绝提供。

## Notebook

从`references/Python人工智能竞赛_配套Notebook.zip`导入10份学生教程Notebook到`curriculum/materials/notebooks/`，没有教师参考答案。页面支持按章节下载到个人目录。包README标明10章合计120个知识单元、合成教学数据；NLTK语料步骤按离线条件处理。

实际运行：使用现有`ai-contest-notebook:stable`镜像，`docker run --rm --network none --memory 4g --cpus 2 --pids-limit 128`，逐本在隔离临时工作目录执行，10本报告0个Notebook error output；每本cell总数依次25、49、73、49、41、73、33、49、57、41；含240个代码cell。GPU未使用。README原先声明“117段成功、3段因NLTK资源仅预期”是源包说明；本次执行得到的判据是Notebook执行器错误输出0，不能据此推断语料依赖的实际分支覆盖，也不宣称语料测试通过。

## HTTP与权限验证

- 新增 `portal/app/services/material_library.py`：catalog allow-list、PDF/Notebook路径限制、symlink/path traversal拒绝、SHA/size校验。
- 新增已登录才可用的`/materials/`、`/materials/reader/{id}`、`/materials/file/{id}`、`/materials/notebook/{id}`。匿名访问跳登录；未知资源404。教师答案文件不在目录且没有接口路径。
- PDF使用浏览器内置阅读器iframe，目录跳转通过实际页码、支持下载。浏览器本地localStorage记录显式打开页码/收藏并按账号ID命名空间区分；无法读取PDF内置viewer滚动位置，不冒充自动阅读追踪/教师看板。
- Notebook为下载，不自动复制进Jupyter工作目录；学生需在JupyterLab上传/放入个人练习目录。
- PASS：`tests.unit.test_material_library` 5项（目录页范围、PDF真实大小/SHA、Notebook结构/sha、路径穿越/符号链接、拒绝教师可见资源）。
- PASS：隔离开发Compose（localhost:18080，独立PostgreSQL、临时数据路径、独立镜像，只运行Postgres+Portal）HTTP：匿名门控；学生登录后目录、2 PDF reader跳页、inline/download响应、3份Notebook下载、未知ID404、teacher answer文案不泄露。`tools/materials/check_http.py`限制只访问localhost:18080。
- PASS：生产部署后管理员只读会话核验 `/materials/`、PDF reader/下载、Notebook下载均200；公网匿名入口303到登录，公网健康和静态JS为200。
- NOT RUN：真实浏览器截图/PDF原生viewer兼容性、手机布局、教师CRUD/封面/版本管理/阅读统计、PDF原生reader滚动追踪。

## 未完成

教材教师管理台、封面上传、发布/撤回、版本管理、服务端阅读进度、收藏知识点同步仍未实现。当前收藏/阅读位置仅本浏览器本账号。教材修改不经教师审核的内容流程尚未设计。
