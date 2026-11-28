# 已知问题

1. **磁盘**: 根分区 457G 已用 95% (剩余约 24G)。GPU 镜像和数据集会挤占空间, 需要扩容或把 DATA_DIR 迁移到其他盘。
2. **Hub 与 Notebook 容器状态不同步**: 若在 Hub 之外停止/删除学生容器, Hub 会在下一次轮询前保持"运行中"记录并返回 503。正常流程经 Hub API 停止则无问题。计划在 Phase 2 增加对账任务。
2b. **已在线 Notebook 与 Hub 重启**: 已通过固定 IP 解决 (D14)。若将来更换网络子网, 需要先停止所有学生 Notebook 再重建网络。
3. **Hub 持有 docker.sock**: DockerSpawner 必需, 等同于宿主 root 权限。Hub 只在内部网络可达, 仅做控制面; 学生代码运行在独立容器内。
4. ~~门户与 Hub 两次登录~~ 已解决 (单点登录, 见 DECISIONS D19): 学生只在门户登录一次。
5. **门户限流为单进程内存计数**: 重启后清零; 当前只跑一个 portal 副本, 可接受。
6. **Hub 状态为 SQLite**: 位于 DATA_DIR/hub。业务数据在 PostgreSQL。
7. **学生容器未限制外网**: 当前 Notebook 使用默认 bridge 网络, 可访问外部网络。离线/网络策略在后续阶段实现。
8. **初始管理员密码**: 保存于 data/secrets/initial_admin.txt, 登录后须立即修改 (当前管理员账号 must_change_password 未强制, 需后续补充)。
9. **测试账号**: stutest_a、stutest_b、stutest_teacher 及 stc* 账号保留在数据库中, 正式使用前需删除。
10. **构建使用宿主机网络**: docker-compose.yml 的 build.network=host, 因为宿主 DNS (systemd-resolved) 对默认 bridge 容器不可达。
11. **学生可自行修改密码**: 教师重置后学生可能改成教师不知道的密码, 这是预期行为; 教师只能再次重置。
12. **GPU 不是显存硬隔离**: RTX 3080 无 MIG。当前仅做并发数量准入; 单个学生可能用满显存并影响同机其他 GPU 学生。
13. **GPU 满时静默回退 CPU**: 学生能继续工作, 但需要在 Notebook 首页明确提示 (目前欢迎页只显示 CPU 模式, 未说明原因)。
14. **idle culler 与考试**: 考试期间未豁免回收。考试前必须修改 IDLE_TIMEOUT 或加入豁免, 这一点在 Phase 5 处理。
15. **pycurl 警告**: idle culler 启动时提示未安装 pycurl, 当前不影响运行 (使用默认 HTTP 客户端)。
16. **旧 CPU 镜像仍被占用**: stutest_a/stutest_b 容器仍基于 ai-contest-notebook-cpu:dev (真实学生在用)。空闲回收生效后可删除该镜像 (释放约1.3G)。
17. **磁盘**: 根分区约 7.5G 剩余 (99%)。统一镜像 10.8G。扩容前不得做大型构建。
18. **JupyterHub 登录页与菜单仍为英文**: JupyterHub 6.2 本身不提供 zh_CN 界面资源。学生入口页 (门户) 为中文, 学生从门户进入 Notebook 后, JupyterLab 界面为中文。登录页保留英文。若要中文化需要自行翻译 Hub 模板。
19. **中文界面未在真实浏览器中截图核对**: 已验证服务端默认语言与翻译包内容, 未做像素级浏览器检查。
20. **已运行的 Notebook 需重启才会应用中文默认值**: 镜像更新后, 新启动的服务器才是中文。仍在运行的旧容器保持英文, 学生保存后停止服务器即可切换。
21. **GPU 权限变更需要重新登录才生效**: 权限在登录时写入 Hub auth_state, 教师修改后学生需要重新登录 (门户会话结束后登录) 才能获得或失去 GPU。
22. **Hub 登出不会结束门户会话**: 点击 Hub 的登出后, 再次打开 /hub/ 会自动重新进入 (门户会话仍有效)。结束全部访问请在门户点击“退出”。
23. **Hub REST API 不经过门户会话校验**: /hub/api/ 仍由 API Token 或 Hub Cookie 保护。登出门户后, 已持有的 Hub API Token 仍然有效, 需要管理员撤销 (后续实现 Token 管理)。
