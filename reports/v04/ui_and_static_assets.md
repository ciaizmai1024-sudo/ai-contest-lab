# V0.4 界面排版与静态资源修复

## 1. 根因：样式表从未被送达浏览器

门户一直有 `portal/app/static/app.css`，但 `portal/app/main.py` 里没有 `StaticFiles` 挂载，nginx 也没有
`/static/` 的 location。因此 `<link rel="stylesheet" href="/static/app.css">` 一直返回
FastAPI 的 `404 {"detail":"Not Found"}`（`Content-Type: application/json`，22 字节），浏览器等于没有样式。

修复（`portal/app/main.py`）：

```python
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")
templates.env.globals["static_version"] = int((BASE / "static" / "app.css").stat().st_mtime)
```

`base.html` 用 `href="/static/app.css?v={{ static_version }}"`，样式改过之后学生刷新页面即可拿到新样式，
不需要手工清缓存；仍为同源本地文件，无 CDN、无外链字体、无 JS。

验证：`curl -o /dev/null -w "%{http_code}" http://127.0.0.1/static/app.css` → `200`，
页面里的链接带 `?v=<mtime>`，返回 9305 字节 CSS（与镜像内文件一致）。

## 2. 界面改动范围（纯 HTML + 普通 CSS）

- `app.css` 重写：CSS 变量配色、顶栏/侧栏（分组标题 + 当前项高亮 + 图标）、卡片、表格
  （`thead` 底色、斑马纹、悬停、数字列右对齐）、状态 pill、按钮三档（主/次/危险）、
  表单网格 `.fields`、筛选条 `.filters`、统计块 `.stats`、空状态 `.empty`、分页 `.pager`、窄屏断点。
- 19 个模板全部改结构标记：`<thead>/<tbody>`、状态 pill、按钮化主操作、空状态提示；
  文字与业务语义未改（“待完成/已由教师确认完成/未开始/已交卷/已到截止时间/练习模拟模式”等断言文案保留）。
- `base.html`：导航分组（学习与作业 / 练习与复习 / 实验环境 / 教学管理）、当前页高亮、角色标签、
  页脚说明（时间均为北京时间、合成教学数据声明）；新增内联 data-URI SVG favicon，消除 `/favicon.ico` 404。
- `student_home.html`：顶部快捷入口按钮行 + 四个统计块；训练安排、模块一/二/三、样题改为带表头的表格。
- `courses.html`：按模块一 → 模块三 → 模块二分节显示，节标题带门数徽标。
- `assignment_detail.html`：180 分钟模拟的计时/状态/开始/截止改为统计块显示，倒计时仍用原内联脚本。

不引入 JavaScript 框架、CSS 预处理器、外部图标或字体；除倒计时脚本与账号删除确认外无新增脚本。

## 3. 冒烟检查（新增 `tools/ui_smoke.py`）

以 admin 登录后逐页请求（本地 nginx），本次实际跑的 16 个页面 + 样式表全部 `200`，无 Jinja 错误、无 5xx：
`/student/`、`/teacher/`、`/teacher/learning`、`/teacher/practice`、`/teacher/resources`、
`/teacher/assignments`、`/courses/`、`/courses/day01-numpy-v1`、`/courses/day14-pytorch-tensor`、
`/practice/?page=1`、`/practice/cv-01`、`/practice/mistakes`、`/review/`、`/assignments/`、
`/student/connect`、`/password`、`/static/app.css`（9305 字节）。

脚本会顺带展开页面里出现的 `/teacher/assignments/<id>`、`/assignments/<id>`；本次 admin 账号没有个人任务，
所以这两类详情页未被该脚本覆盖，它们由 `test_course_materials` 的 200 断言覆盖（见下）。

（脚本会把页面中的 `/teacher/assignments/<id>`、`/assignments/<id>`、题目详情页一并展开访问。）

## 4. 改版过程中被测试挡住的两处（不是测试误报）

1. `practice_mistakes.html` 我一度把上下文变量写成 `mistakes`，实际是 `rows`（`_question_ctx`），
   且行内没有 `mastered` 字段。`tests/integration/test_practice.test_03` 立即 FAIL（错题本显示 0 题），
   已按真实上下文改回并去掉不存在的字段。
2. `course_detail.html` 课件行 `<li>` 与 `<span>` 之间被我加了换行缩进，
   `tests/integration/test_course_materials` 的 `<li><span>文件名` 定位失败。已恢复紧邻写法，测试不动。
   同文件中按标签排版定位教师练习统计行的正则改为按列序匹配（`<td>学生</td>\s*<td…>(\d+)</td>…`），
   断言的数值（2 次提交 / 1 道不同题）不变；原写法把整行标签排版也当契约，改版必碎。

## 5. 回归测试结果（本轮实跑）

| 套件 | 结果 |
| --- | --- |
| `python3 -m unittest discover -s tests/unit` | PASS 54 |
| `tests/integration/test_phase1.py` | PASS 14 |
| `tests/integration/test_session_security.py` | PASS 8 |
| `tests/integration/test_gateway_security.py` | PASS 6 |
| `tests/integration/test_locale.py` | PASS 5 |
| `tests/integration/test_admin_accounts.py` | PASS 14 |
| `tests/integration/test_releases.py` | PASS 6 |
| `tests/integration/test_practice.py` | PASS 11 |
| `tests/integration/test_course_materials.py` | PASS 4 |
| `tests/integration/test_course_day.py` | PASS 6 |
| `tests/integration/test_ide_token.py` | PASS 3 |
| `tests/integration/test_unified_env.py` | NOT RUN（本轮未重跑；GPU 仍被宿主其他项目占用，见 KNOWN_ISSUES #45） |

集成合计 77 项 PASS（须在仓库根目录运行，涉及 docker 的套件用 `sg docker -c "python3 …"`）。

## 6. 仍未验证

- **浏览器里的实际观感未做像素级核对**：宿主没有 Playwright/Chromium，只确认了 DOM 结构与 CSS 已送达
  （与 KNOWN_ISSUES #19 同一限制）。窄屏/手机断点、emoji 图标在不同系统的显示效果未实测。
- 未做视觉回归对比（改版前后截图），只有文字断言与逐页 200 冒烟。
- JupyterLab 本体界面不在本次改动范围（Lab 自带样式，走 `/hub/`、`/user/`）。
