# 当前状态 (Sprint 0 检查, 2026-11-28)

## 已运行的平台
| 组件 | 状态 | 说明 |
|---|---|---|
| nginx / portal / postgres / jupyterhub | 运行中 (portal healthy) | docker compose, 局域网 80 端口 |
| 学生登录 (门户账号 -> Hub) | 可用 | 集成测试 14 项通过 |
| 独立 Notebook 工作目录 + 持久化 | 可用 | 停止后文件保留, 已测试 |
| 统一学生镜像 ai-contest-notebook:stable | 可用 | CPU/GPU 模式测试通过 |
| GPU | 驱动正常, 容器内 CUDA 可用 | RTX 3080; 未做并发压测 |
| 欢迎 Notebook (curriculum/welcome) | 可用 | 首次启动自动复制 |
| 旧 CPU 镜像 ai-contest-notebook-cpu:dev | 仍被 stutest_a/b 使用 | 空闲回收后可删 |

## 教学资源
| 资源 | 状态 |
|---|---|
| 学生组样题分析 | 已完成 (docs/sample_analysis_student.md) |
| 学生组模块三 (OpenCV 银行卡) | 本次开始实现 |
| 学生组模块一 (电信客户分析) | 未开始 |
| 学生组模块二 (PyTorch 天气分类) | 未开始 |
| 职工组样题 | 仅分析, 未复刻 |
| 26 天课程 | 未开始 |
| 300 道专项题 | 未开始 |
| 模拟考试 | 未开始 |

## 阻塞问题
1. **磁盘 99% (剩 7.5G)**: 大型数据、课程和镜像都会受影响。需要管理员扩容或迁移 Docker 根目录。
2. 旧 CPU 镜像占用 1.3G, 等待 stutest 容器被空闲回收。
3. 测试账号 itest_*, stutest_* 仍在数据库中, 正式开放前需清理。

## 已知风险
- 样题 PDF 无官方资源包, 所有 Notebook/数据均为校内功能复刻版。
- 模块二 (PyTorch) 的 24x50x50 结构为自行推算 (见 DECISIONS.md D5)。

## Sprint 1 结束时的状态 (本次提交)
- 学生登录后已可看到并运行: 欢迎页, 学生组样题模块三学生版 (8 空).
- 已通过质量门的资源: 仅 学生组模块三 (学生版 + 教师版).
- 未完成: 模块一、模块二、职工组、课程、题库、模拟赛.
