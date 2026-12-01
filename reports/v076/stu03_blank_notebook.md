# stu03 JupyterLab 空白页排查与缓解

## 根因

只读检查`nb-stu03`的Jupyter Server日志，发现文件浏览/API请求`GET /user/stu03/api/contents`和`/api/nbconvert`返回500，异常为`RuntimeError: can't start new thread`。容器`pids_limit=512`，实测`pids.current=513`；约502个任务属于多个Python进程/科学计算线程池。线程/PID额度耗尽导致JupyterLab无法加载Contents，页面表现为空白。不是Notebook路径或文件缺失。

## 立即缓解

- 未停止或重启stu03、未改写文件/内核；只将该运行容器PIDs上限临时从512提升到768，避免丢失内存中未保存的状态。
- 缓解后只读探测`/user/stu03/api/status`和`/api/contents`均HTTP 200；随后复查pids.current=564/768。Portal/Hub版本升级期间该Notebook容器ID保持不变。

## 防复发

- Portal/Hub v0.7.6已部署。Hub为**新spawn**的Notebook容器注入`OPENBLAS_NUM_THREADS`、`OMP_NUM_THREADS`、`MKL_NUM_THREADS`、`NUMEXPR_NUM_THREADS`、`BLIS_NUM_THREADS`、`NUMBA_NUM_THREADS`等=1；默认安全PIDs限额仍512。
- 当前stu03旧容器不会自动继承新环境变量；用户保存工作后，可通过「Stop My Server」或Portal退出（v0.7.8会请求Hub停止本人server）再启动个人Notebook，才会回到512限制并使用单线程池。现有容器临时768上限不重启会继续有效。

## 验证

- PASS：host unit 163项，158 PASS、5因host缺SQLAlchemy SKIP；Hub线程限制helper单测通过。
- PASS：Portal/Hub v0.7.6 healthy，公网首页/healthz通过；stu03 API status/contents恢复200。
- NOT RUN：stu03真实浏览器渲染和保存后重启到单线程配置的端到端验收。用户刷新当前页面确认恢复前，不要关闭当前server，以免丢失未保存的kernel状态。
