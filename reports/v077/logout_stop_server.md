# V0.7.7 logout stop-server尝试（已由v0.7.8替代）

v0.7.7曾尝试从Portal logout服务端转发浏览器Hub cookie到Hub API。由于JupyterHub登录cookie可能限定在`/hub/`路径，不保证随Portal `/logout`请求传入；因此该方案不能可靠保证停止用户server。此报告不作为生产同步停止Notebook的验收结论。

v0.7.8改为Hub内网专用`/hub/internal/portal-stop-server`，由Portal凭共享内部token提交当前签名session用户名，Hub仅停止该用户默认server。最终实现、验证和限制见`reports/v078/logout_stop_server.md`。
