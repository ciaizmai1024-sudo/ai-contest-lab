# TODO (V0.3, 按"最终执行优先级"排列)

更新: 2026-11-28。第一优先(P0 安全)、第二优先(Day03–Day09)、发布系统基础 已完成。

## 第一优先: 安全 / 磁盘 / 持续可用
- [x] 状态文档统一 (CURRENT_STATUS 为唯一来源)
- [x] 课程下发安全加固 (目录描述符 + O_NOFOLLOW、符号链接逃逸测试、并发锁、下发日志 JSONL、重新领取)
      → hub/services/seeding.py, tests/unit/test_seeding_security.py 15 项 PASS
- [x] nginx 提取并覆盖 X-Portal-Role (客户端伪造头清除; /hub/api/ 与 /user/ 置空)
- [x] 首次登录强制改密在所有门户页面 + Hub 入口生效 (session_gate 中间件, whoami 返回 401)
- [x] 门户退出同时清除 Hub Cookie; 密码重置/禁用/改角色后旧 Cookie 立即失效 (session nonce)
- [x] 公网 HTTPS 安全 Cookie (只在 PUBLIC_HTTPS_HOSTS + X-Public-Scheme 时加 Secure, 不盲信 X-Forwarded-*)
- [x] 教师答案不进入 Hub 镜像/学生容器; 已从 Git 索引移除 teacher_resources/ 并 gitignore
- [ ] **仓库仍为公开仓库**: teacher_resources/ 已停止推送, 但历史里仍有旧答案副本 → 需管理员
      改私有仓库 (推荐) 或历史改写 (见 docs/SECURITY.md)
- [ ] 凭证轮换: admin / stu01 / stu02 的默认口令 asdfzxcv 已出现在公开历史中
- [ ] 学生容器网络隔离加强 (默认不可达数据库/控制面; 考试模式禁外网) — 目前靠 Hub 网络分段, 未做显式 netlink 限制
- [ ] 磁盘空间预警脚本 (当前 24G 可用, 95% 已用)

## 第二优先: Day03–Day09 教学资源 (模块一) — 全部已发布并通过 9 项质量门
- [x] Day01 NumPy、Day02 Pandas
- [x] Day03 数据清洗 (文本缺失 / replace / to_numeric / dropna / drop)
- [x] Day04 布尔索引 / quantile / IQR 异常值
- [x] Day05 apply / lambda / map 特征工程
- [x] Day06 Matplotlib (bar / hist / plot / subplot / savefig)
- [x] Day07 Seaborn (countplot / hue / boxplot / histplot / crosstab / heatmap)
- [x] Day08 Scikit-learn (get_dummies / train_test_split / StandardScaler / RandomForest / 特征重要性)
- [x] Day09 模块一 13 步骤综合模拟 (讲解 / 函数名 / 参数 / 完整补全 / 独立实训 / 无提示测试)
- [ ] 模块一变体数据集: 银行客户流失 / 电商客户 / 工业数据 (同一流程再练一遍, 防背答案)
- [ ] 样题 sample-student-m1 / m3 的 Level 0/1/2/4 分档版本

## 第三优先: 课程发布系统 + 165 题在线练习
- [x] curriculum/manifest.json 统一课程清单 (Hub 与门户共用, sha256-tree 校验)
- [x] 课程只读挂载发布 (发新课程不需要重建 Hub/Notebook 镜像)
- [x] 发布 / 撤回 / 版本 / 主动领取 / 重新领取 / 一键打开 Notebook (publish_course.py + seeding + 门户按钮)
- [x] 165 题在线专项练习 (NumPy 25 / Pandas 80 / Matplotlib 20 / Seaborn 20 / sklearn 20)
      + tools/check_question_bank.py (165 题镜像实跑 0 失败; 反向错误答案测试 PASS)
- [x] 学生在线答题、即时判分、错题本、教师进度统计 (portal /practice/, /practice/mistakes, /teacher/practice; 集成 9 项 PASS)
- [ ] 受限评分容器 (当前 165 题仅做 exact-answer 字符串判分, 非任意 Python 代码沙箱)

## 第四优先: 教师进度与错题训练
- [ ] 班级管理 / CSV 导入 / 布置练习 / 提交查看 / 人工评分 / Excel 导出 / 掌握度与错题本
      (下发日志 data/users/<账号>/.seed_state/deliveries.jsonl 已是教师侧统计入口)

## 第五~第七优先 (本轮未开始, 明确记录)
- [ ] 模块三 OpenCV 四天课程 (现有 sample-m3 只有 8 空样题复刻)
- [ ] 模块二 PyTorch 七天课程 (需要真实训练权重 + GPU 时间, 不能伪造)
- [ ] 180 分钟模拟考试系统 (先一套完整卷)
- [ ] 自动评分容器化 (受限、无网、非 root、资源限制)
- [ ] Alembic 迁移 / 备份与恢复演练 / GitHub Actions

## 运维待办
- [ ] 磁盘扩容或迁移 Docker 根目录 (管理员决定, 方案见 docs/disk_migration_plan.md)
- [ ] 测试账号清理 (itest_*, stutest_*, stu1/stu2/stu03); stutest 回收后可删旧 CPU 镜像
- [ ] frpc 改为 systemd 服务 (公网入口依赖前台进程)
