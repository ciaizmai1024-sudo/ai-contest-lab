# 进度

## 会话 1 (Phase 0)
- 主机探测、两份样题 PDF 全文分析 (docs/sample_analysis_*.md, sample_comparison.md, knowledge_mapping.md)。

## 会话 2 (授权安装 + Phase 1)
- 管理员授权 (sudo.txt) 安装 Docker 29.10.1、Compose v5.8.1、NVIDIA Container Toolkit; 用户加入 docker 组。GPU 容器可访问 RTX 3080 已验证。
- Phase 1 完成核心闭环: 门户(FastAPI)+ JupyterHub(DockerSpawner)+ PostgreSQL + Nginx; 学生独立 CPU Notebook; 隔离、资源限制、持久化均由测试验证 (13 项 OK)。
- 部署方式: `scripts/install.sh` (已执行, 幂等)。入口见 reports/phase1/status.txt。
- 注意: `docker compose` 需要 docker 组, 新登录会话后自动生效。

## 下一步
1. Phase 2: GPU 镜像 (PyTorch CUDA)、GPU 准入/排队、空闲回收、容器状态对账。
2. Phase 3: 样题 Notebook 生成与自动验证。
3. 磁盘: 仅剩 ~24G, GPU 镜像前需确认空间。

## 会话 3
- 入门 Notebook (curriculum/welcome, 首次启动自动复制) 已完成并通过测试。
- 测试账号改为 itest_a/itest_b (不再触碰真实学生 stutest_a)。
- GPU 版 PyTorch 镜像 ai-contest-notebook-gpu:dev 已构建并在 RTX 3080 上验证 (torch 2.14.1+cu130)。
- **磁盘警告**: 根分区 98% 已用, 剩余约 8.9G。GPU 镜像 10.1G。需要管理员扩容或迁移 Docker 数据目录后再继续 (CPU 依赖补齐、样题 Notebook 都需要空间)。
- 尚未做: CPU 镜像补 OpenCV/NLTK/数据 (已暂停, 等待磁盘决策); 样题 Notebook。

## 会话 4 (统一 Notebook 架构)
- 只保留 ai-contest-notebook:stable 一个学生镜像; CPU/GPU 为启动时选择。
- 新增: GPU 准入 (上限4, 超限回退 CPU), GPU 权限 (教师开关 + CLI), idle culler, 欢迎页设备显示, 统一环境测试 (7 项) 与 CPU/GPU 环境检查脚本。
- 修复: 缺少 JUPYTERHUB_CRYPT_KEY 导致 Hub 崩溃循环 (已写入 .env 并由 install.sh 生成)。
- 测试: test_phase1 14 项 + test_unified_env 7 项 + 单元测试 5 项 通过。
- 未做: 样题/课程/题库/考试 (按指令优先级, 尚未开始); 并发压测; 显存监控页。

## 账号重置 (操作记录)
- 备份: data/backups/portal_before_purge_20261128_115051.sql (删除前完整数据库转储, 含全部账号)
- 删除门户全部 23 个账号 (含 admin、教师账号、测试账号、stutest_a/stutest_b), 审计日志保留 (action=purge_all_users)。
- 删除前已通过 Hub API 停止这些账号的运行中 Notebook (0 个剩余)。
- 学生工作目录 data/users/* 未删除 (数据不属于账号记录)。
- 新建: stu1、stu2 (学生, 默认密码 asdfzxcv, 未强制首次修改)。验证: 门户登录成功, 单点登录进入 Hub, 错误密码被拒绝。
- **当前没有教师或管理员账号**。需要创建后才能在网页端管理学生。

## admin 恢复与账号管理 (操作记录)
- admin 从删除前备份恢复 (同一行、同一密码哈希)。备份显示 admin 的哈希与初始文件不符 (删除前已改过密码), 因此原密码无法恢复。
- 已为 admin 生成新随机密码, 保存在 data/secrets/initial_admin.txt (权限600), 首次登录须修改。
- 账号管理页面 (/teacher/) 已改为: admin 可以创建/修改学生、教师、管理员账号, 可以设置用户名、初始密码、角色、GPU 权限、启用状态; 教师只能管理学生账号。
- 新增 CLI: delete-user (拒绝删除最后一个启用中的管理员)。

## VPS 858144.xyz 释放 443 端口 (操作记录)
- 原状态: nginx 443 由 /etc/nginx/sites-available/858144.xyz 的 server 块反向代理到 127.0.0.1:30141 (pi-web.service, Pi Web v0.18.0)。30141 仅被该站点引用。
- 操作: 备份 /root/backup-443-20261128_040540 (完整 /etc/nginx、pi-web.service unit、原站点文件); systemctl stop pi-web.service; 去掉 443 server 块 (保留 80 块); nginx -t 通过后 reload。
- 结果: 443 与 30141 不再监听; pi-web.service 为 inactive (仍为 enabled, 重启后会自动启动); 3000、8787、8443、30140 正常; 11434 的 502 为原有状态 (frp 18003 后端未连接)。
- 回滚: 将备份中的 nginx 目录与 pi-web.service 复制回原位, 执行 systemctl start pi-web.service 与 nginx -t && systemctl reload nginx。
- 副作用: 80 端口的 301 跳转指向 https://858144.xyz, 但 443 已关闭, 访问 http 会失败, 需要按新的443服务重新配置。

## 公网访问 https://858144.xyz (方式: frp tcp 隧道 + VPS nginx 443)
- 本机 ~/frpc-llama.toml 新增代理 ai-contest-lab: 127.0.0.1:80 -> 858144.xyz:18006 (已 frpc reload, 其它隧道未受影响)。frpc 配置含令牌, 不在仓库内。
- VPS: /etc/nginx/sites-available/858144.xyz 恢复 443 块, 反代 127.0.0.1:18006, X-Forwarded-Proto https。备份: /root/858144.xyz.before-platform.<时间戳>。
- 本地 nginx 模板新增 absolute_redirect off, 使跳转保持 https 公网地址与局域网 http 地址。
- 验证: https://858144.xyz/healthz 200; http 301 到 https; 门户登录 (stu01) 后 /hub/ 自动进入 /user/stu01/lab (SSO 在公网 https 下通过)。
- 注意: COOKIE_SECURE 仍为 0 (局域网 http 仍需可登录); 公网访问 cookie 未加 Secure 标记。

## 课程下发修复 (学生看不到 Day01/Day02)
- 原因: 资源下发只在 Notebook 启动 (pre_spawn) 时执行。Day01/Day02 发布前已启动的学生服务器不会再次执行, 学生目录里没有课程。
- 修复: 下发逻辑移到 hub/services/seeding.py (只补缺失、不覆盖、按发布记录标记、父目录归学生所有)。
  1) 对所有现有学生目录执行一次补发 (python -m services.seeding backfill), 正在运行的 Notebook 无需重启即可看到;
  2) 学生登录 Hub 时也会补发 (gateway_auth), 以后发布新课程, 学生下次登录即可获得。
- 验证: tests/integration/test_course_day.py (6 项, 含“只登录即下发”); test_releases 等回归通过。
