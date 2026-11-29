# Playwright截图说明

截图在隔离`ai-contest-v05verify` Portal/Postgres栈生成，使用临时学生`v05prodcheck`/教师`v05teach`和合成的PracticeAction/ReviewState fixture；不包含生产学生、密码或Token。浏览器为Playwright 1.55.0、Chromium 140，浏览器和npm cache仅临时安装在`/tmp`，不成为Portal依赖。

截图清单：

- `student-home-desktop.png` — 学生工作台，桌面1440px。
- `materials-desktop.png`、`material-reader-desktop.png` — 两册教材目录与PDF原生iframe。
- `visual-lab-40-desktop.png` — 40实验列表；`visual-lab-conv-desktop.png` — 控件修改后的Conv2d结果。
- `student-mastery-desktop.png`、`teacher-mastery-desktop.png` — 合成测试证据下学生/教师视图。
- `materials-mobile-390.png`、`visual-lab-conv-mobile-390.png` — 390px窄屏。

自动检查`tests/browser/v05_ui_smoke.cjs`：登录、主要页面导航、Conv2d输入变化结果更新、无JS pageerror/console error、390px页面宽度不横向溢出。浏览器用例不是Firefox/Safari全兼容或教师现场教学验收。
