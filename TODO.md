# TODO (V0.2, 按"最终执行优先级"排列)

## 第一优先: 安全修复 / 磁盘保护 / 持续可用
- [x] 状态文档统一 (CURRENT_STATUS 为唯一来源)
- [ ] 教师资源停止进入公开仓库 + 私有仓库/独立目录迁移方案 (历史改写待管理员确认)
- [ ] 凭证轮换建议: admin / stu01 / stu02 (asdfzxcv 已公开)
- [ ] 课程下发安全加固 (符号链接逃逸、路径校验、并发锁、下发日志、重新领取)
- [ ] nginx 正确提取并覆盖 X-Portal-Role (客户端伪造头必须清除)
- [ ] 首次登录强制改密在所有门户页面生效 (不只登录页)
- [ ] 门户退出同时停止 Hub 服务器与清除 Hub Cookie
- [ ] 密码重置 / 账号禁用后旧会话失效
- [ ] 公网 HTTPS 安全 Cookie; 代理链可信 (不盲信 X-Forwarded-*)
- [ ] 学生容器网络隔离 (不可达数据库/控制面/其他学生), 考试模式禁外网
- [ ] 磁盘空间预警脚本

## 第二优先: Day03–Day09 教学资源 (模块一)
- [x] Day01 NumPy, Day02 Pandas 已发布
- [ ] Day03 数据质量分析与清洗 (缺失值 / 空字符串 / replace / to_numeric / dropna / drop)
- [ ] Day04 布尔索引 / quantile / IQR 异常值
- [ ] Day05 apply / lambda / map 特征工程
- [ ] Day06 Matplotlib 条形图 / 直方图 / 坐标轴 / 布局
- [ ] Day07 Seaborn 计数图 / 箱线图 / 核密度 / 交叉表 / 堆叠图
- [ ] Day08 One-Hot / StandardScaler / train_test_split / 随机森林 / 特征重要性 / 相关性热力图
- [ ] Day09 模块一完整限时模拟 (五种版本)
- [ ] 模块一变式: 银行客户流失 / 电商客户 / 工业数据
- [ ] 每天必须含: 讲解、最小示例、函数名填空、参数填空、完整补全、≥5 错误修复、独立实训、限时测试、教师答案、运行报告

## 第三优先: 课程发布系统 + 165 题
- [ ] curriculum/manifest.json 统一课程清单 (Hub 与门户共用)
- [ ] 课程只读挂载发布 (发新课程不需要重建 Hub/Notebook 镜像)
- [ ] 发布 / 撤回 / 版本 / 班级 / 主动领取 / 重新领取 / 一键打开 Notebook
- [ ] 在线专项练习系统 (第一批 165 题: NumPy25 Pandas80 Matplotlib20 Seaborn20 sklearn20)
- [ ] 受限评分容器 (未完成前用结构化填空校验 + 教师人工评分)

## 第四优先: 教师进度与错题训练
- [ ] 班级管理 / CSV 导入 / 布置练习 / 提交查看 / 人工评分 / Excel 导出 / 掌握度与错题本

## 第五~第七优先 (本轮未开始, 明确记录)
- [ ] 模块三 OpenCV 四天 / 模块二 PyTorch 七天 (需要真实权重与 GPU 时间)
- [ ] 180 分钟模拟考试系统 (先一套)
- [ ] 自动评分容器化 (受限、无网、非 root、资源限制)
- [ ] Alembic 迁移 / 备份与恢复演练 / GitHub Actions

## 运维待办
- [ ] 磁盘扩容或迁移 Docker 根目录 (管理员决定, 方案见 docs/disk_migration_plan.md)
- [ ] 测试账号清理 (itest_*, stutest_*); stutest 回收后可删旧 CPU 镜像
- [ ] frpc 改为 systemd 服务 (公网入口依赖前台进程)
