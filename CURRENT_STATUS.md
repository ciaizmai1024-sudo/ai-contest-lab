# 当前状态 (V0.2 复查, 2026-11-28)

基线提交: 672a0a3 → 本轮完成后新增提交。本文档是唯一的"当前状态"来源; 早期文档 (SPRINT_PLAN / 旧 CURRENT_STATUS 段落) 若与此冲突, 以本文档为准。

## 本轮 (2026-11-28 冲刺) 新增
| 项 | 状态 |
|---|---|
| P0 安全: 下发符号链接防护、会话失效、nginx 角色头、强制改密覆盖 Hub、公网 Secure Cookie | 已完成 (单元 15 + 集成 31 测试 PASS) |
| 课程发布系统 (curriculum/manifest.json + publish_course.py + 只读挂载, 不重建镜像) | 已完成 |
| Day01–Day09 全部发布, 每天 9 项质量门 PASS | 已完成 |
| 在线题库 165 题 (NumPy25/Pandas80/Matplotlib20/Seaborn20/sklearn20), 镜像实跑全过 | 已完成 |
| 学生在线练习、错题本、教师答题统计 | 已完成 (practice 集成 9 项 PASS) |
| 学生首页按 manifest 显示 Day01–Day09 已发布 | 已完成 |
| 仓库仍为公开, teacher_resources/ 历史残留 | 待管理员处理 (docs/SECURITY.md) |
| 磁盘 | 24G 可用 / 95% 已用, 未变 |

## 运行中的平台
| 组件 | 状态 | 说明 |
|---|---|---|
| nginx / portal / postgres / jupyterhub | 运行中 | compose 4 服务, 局域网 http://172.22.22.131/, 公网 https://858144.xyz (frp) |
| 学生单点登录 (门户 → Hub) | 可用 | nginx auth_request + 网关密钥, 集成测试通过 |
| 独立 Notebook 工作目录 + 持久化 | 可用 | 停止后保留, 已测试 |
| 统一镜像 ai-contest-notebook:stable (CUDA) | 可用 | 10.8GB, CPU/GPU 同一镜像 |
| GPU 准入 (上限 4) | 可用 | 超限自动回退 CPU |
| 课程自动下发 | 可用 | 登录时下发 + backfill 命令; 只补缺不覆盖 |

## 宿主机资源 (本轮实测, 重要)
- 磁盘 /: 457G, 已用 411G, **可用 24G (95%)**。Docker 镜像 13.2GB, 构建缓存 13.4GB (仅 0.96G 标记为可回收)。
- 内存: 62G 总量, **已用 56G, 可用约 6G** (宿主机上还有其他 AI 项目在运行)。
- GPU: RTX 3080 **12288MiB 中已用 11889MiB, 利用率 99%** — 被宿主机其他 AI 项目占用, 学生当前实际上只能用 CPU。
- 结论: **本轮不进行大型镜像构建 / 大数据集生成**; 课程改为只读挂载发布, 不需要重建镜像。

## 教学资源
| 资源 | 状态 |
|---|---|
| 学生组样题分析 (三个模块) | 已完成 (docs/sample_analysis_*.md, docs/knowledge_mapping.md) |
| 模块三 (OpenCV 银行卡) 样题复刻 L3 | 已发布 (8 空) |
| 模块一 (电信客户流失) 样题流程版 A | 已发布 (53 空) |
| Day01 NumPy / Day02 Pandas 课程包 | 已发布, 质量门全通过 |
| Day03–Day09 | 本轮开发中 |
| 模块二 (PyTorch 天气 CNN) | 未开始 (需要真实权重, 不得伪造) |
| 26 天课程 / 五套模拟赛 / 职工组复刻 | 未开始 |
| 专项练习题库 (165 题) | 未开始 |

## 阻塞与安全事项
1. **GitHub 仓库是公开的** (`private: false`), 而 `teacher_resources/` 已随提交进入远端历史 → 教师答案对外可见。需要: 改为私有仓库, 或将教师资源迁出仓库 (本轮已停止跟踪并提供迁移脚本)。历史改写需管理员决定。
2. 明文口令出现在文档与测试中 (`asdfzxcv` 也是 stu01 当前密码) → 建议立即轮换 admin / stu01 / stu02。
3. 磁盘 95%、内存仅剩 6G、GPU 已被其他项目占满 → 压测与安全隔离实施需谨慎。
4. 测试账号 itest_*, stutest_* 仍在数据库; stutest 容器仍引用旧 CPU 镜像 (不能全局清理)。

## 本轮 (V0.2) 进度
见 TODO.md 与 TEST_REPORT.md 的 V0.2 章节。
