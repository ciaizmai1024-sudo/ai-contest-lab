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
