# Playwright截图说明

截图均在隔离开发栈生成：前9张来自`ai-contest-v05verify`临时学生`v05prodcheck`/教师`v05teach`及合成Mastery fixture；Notebook评卷与教师日看板4张来自`ai-contest-v05grade2`临时学生`v05day01`/教师`v05teacher1`。不含生产学生数据/凭证。浏览器为Playwright 1.55.0、Chromium 140，工具与浏览器文件仅在`/tmp`，不成为应用依赖。

截图清单（13张）：

- `student-home-desktop.png` — 学生工作台，桌面1440px。
- `materials-desktop.png`、`material-reader-desktop.png` — 两册教材目录与PDF原生iframe。
- `visual-lab-40-desktop.png` — 40实验列表；`visual-lab-conv-desktop.png` — 控件修改后的Conv2d结果。
- `student-mastery-desktop.png`、`teacher-mastery-desktop.png` — 合成测试证据下学生/教师视图。
- `materials-mobile-390.png`、`visual-lab-conv-mobile-390.png` — 390px窄屏。
- `student-notebook-grading-desktop.png`、`student-notebook-grade-detail-desktop.png` — 学生评卷列表与题目反馈。
- `teacher-daily-progress-desktop.png`、`teacher-daily-student-desktop.png` — 每日班级摘要与学生明细。

Notebook grading/daily-progress截图用临时Day01学生和合成记录（9/9），不含真实学生信息。

自动检查`tests/browser/v05_ui_smoke.cjs`：登录、主要页面导航、Conv2d输入变化结果更新、无JS pageerror/console error、390px页面宽度不横向溢出。浏览器用例不是Firefox/Safari全兼容或教师现场教学验收。
