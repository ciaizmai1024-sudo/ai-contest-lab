# V0.5 浏览器验收

`v05_ui_smoke.cjs`使用Playwright+Chromium，对隔离Portal做真实浏览器登录、页面检查、控件操作和截图。脚本硬限制`PORTAL_URL`为`http://127.0.0.1:18080`，拒绝生产/公网地址；测试账号/密码通过本机临时文件读入，截图只含隔离开发账号。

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

覆盖学生首页、教材中心/PDF viewer、40实验列表、Conv2d交互、学生/教师mastery页面；390px手机宽度测材料/实验页水平溢出。文件本身只执行读取/登录/交互，不创建业务记录。
