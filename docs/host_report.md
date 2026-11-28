# 服务器环境报告 (Phase 0)

探测时间: 2026-11-28 (主机系统时钟)。以下为实际命令输出摘要。

| 项目 | 结果 |
|---|---|
| OS | Ubuntu 24.04.5 LTS, kernel 6.8.0-142, x86_64 |
| CPU | i7-12700KF, 20 线程 |
| 内存 | 62 GiB 总量, 约 59 GiB 可用 |
| 磁盘 | /dev/nvme0n1p2 457G, **仅约 24~31G 可用 (93~95% 已用)** |
| GPU | RTX 3080 12288MiB, 驱动 595.99.02, CUDA 13.2 (驱动侧), 空闲 |
| Docker / Compose | **未安装** (`docker: command not found`) |
| NVIDIA Container Toolkit | 未安装 (依赖 Docker) |
| sudo | 需要密码, 当前 Agent 无免密 sudo; 用户不在 docker 组 |
| 已占端口 | 22, 53(本地), 631, 2121, 3350, 7500, 30141 等; **80/443/5432/6379 未被占用** |
| 内网 IP | 172.22.22.131/24 (enp7s0) -- 不是示例的 192.168.1.200, 地址必须可配置 |
| 系统 Python | 3.12.3 (不修改; 项目使用独立 .venv 仅供开发期校验内容) |
| 出网 | pypi.org 可达; download.pytorch.org 返回 403 (HEAD) |

## 阻塞项 (需管理员授权, Agent 未执行)
1. 安装 Docker Engine + Compose V2 (需要 sudo)。
2. 安装 NVIDIA Container Toolkit 并 `nvidia-ctk runtime configure --runtime=docker` (修改 /etc/docker/daemon.json, 需 sudo)。
3. 将部署用户加入 docker 组。
4. 磁盘空间: GPU 镜像 (torch+CUDA) 约 8~10GB, CPU 镜像约 3GB, 加上数据集和学生目录, 24G 余量非常紧张。需管理员确认数据目录位置(`DATA_DIR`)或清理/扩容。

在以上完成之前, 所有 Docker 相关验收项为 **BLOCKED**, 不会标记 PASS。
