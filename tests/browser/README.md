# V0.5 浏览器验收

`v05_ui_smoke.cjs`使用Playwright+Chromium，对隔离Portal做真实浏览器登录、页面检查、控件操作和截图；`notebook_grade_smoke.cjs`针对18085隔离Portal做Notebook评卷页/教师日报截图。脚本硬限制`PORTAL_URL`为`http://127.0.0.1:18080`或grader隔离栈`http://127.0.0.1:18085`，拒绝生产/公网地址；测试账号/密码通过本机临时文件读入，截图只含隔离开发账号。

本轮Playwright 1.55.0及Chromium安装在`/tmp`，不进入应用依赖、不使用CDN资源运行产品。运行示例：

```bash
PLAYWRIGHT_BROWSERS_PATH=/tmp/acl-playwright-browsers \
NODE_PATH=/tmp/acl-playwright/node_modules \
PORTAL_URL=http://127.0.0.1:18080 \
STUDENT_USER=v05prodcheck \
STUDENT_PASSWORD_FILE=/tmp/v05-verify-student-password \
TEACHER_USER=v05teach \
TEACHER_PASSWORD_FILE=/tmp/v05-verify-teacher-password \
SCREENSHOT_DIR=reports/v05/screenshots \
node tests/browser/v05_ui_smoke.cjs
```

覆盖学生首页、教材中心/PDF viewer、40实验列表、Conv2d交互、学生/教师mastery页面；390px手机宽度测材料/实验页水平溢出。评卷截图使用`PORTAL_URL=http://127.0.0.1:18085`、`STUDENT_USER=v05day01`、`TEACHER_USER=v05teacher1`和对应私密临时密码文件运行`node tests/browser/notebook_grade_smoke.cjs`。文件本身只执行读取/登录/交互，不创建业务记录。

## V0.6 JupyterLab 图片MIME smoke

`jupyterlab_image_display_smoke.cjs`只允许连接一次性本地`http://127.0.0.1:18888`服务，不会访问生产或公网。用仅挂载staging只读的`ai-contest-notebook:stable`启动JupyterLab，打开`staging/v06/official-sample-alignment/chart_mime_smoke.ipynb`并运行三个代码格；脚本断言Matplotlib、Seaborn、OpenCV各有完整、尺寸非零的PNG `<img>` 节点，并保存截图。服务停止后截图保存在`reports/v06/screenshots/official-mime-jupyterlab.png`。此smoke在V0.6开发容器PASS，不代表学生生产Hub验收。
