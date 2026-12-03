# 测试报告

## Phase 0 / 环境
| 验收项 | 状态 | 证据 |
|---|---|---|
| 主机环境探测 | PASS | docs/host_report.md, scripts/check_host.sh |
| Docker Engine 29.10.1 + Compose v5.8.1 安装 | PASS | 管理员授权安装后 `docker version` |
| NVIDIA Container Toolkit 安装并注册 nvidia 运行时 | PASS | `docker info` Runtimes 含 nvidia |
| 容器内访问 RTX 3080 (`--gpus all`) | PASS | nvidia-smi 在容器内输出 "NVIDIA GeForce RTX 3080, 12288 MiB" |
| 部署用户加入 docker 组 | PASS | `id wubin` 含 docker(988) |

## Phase 1 / 基础平台 (reports/phase1/)
命令: `sg docker -c "python3 -m unittest -v tests/integration/test_phase1.py"`
结果 (最终一次): **14 项 OK**, 证据 `reports/phase1/integration_unittest_final.log`

| 验收项 | 状态 | 对应测试 |
|---|---|---|
| Compose 核心服务启动并健康 (postgres/portal/jupyterhub/nginx) | PASS | scripts/install.sh, status.txt |
| 内部接口 /internal/ 不对外暴露 | PASS | test_01 |
| 门户密码错误被拒绝 | PASS | test_02 |
| 学生不能进入教师后台 | PASS | test_03, TeacherPortal |
| 内部校验接口需要共享令牌 | PASS | test_04 |
| JupyterHub 登录错误密码被拒绝 | PASS | test_05 |
| 学生登录 Hub 并启动独立 CPU Notebook | PASS | test_06 |
| 学生不能访问他人 Notebook 服务器 | PASS | test_07 |
| 容器安全参数: 非root(1000)、非特权、cap_drop ALL、no-new-privileges、2G内存、2核配额、pids 512、只挂载本人目录、不挂 docker.sock | PASS | test_08 |
| 两个学生文件互相隔离; Python 可运行 | PASS | test_09 |
| 停止服务器后文件保留, 重新启动可读回 | PASS | test_10 |
| 教师创建学生, 初始密码首次登录强制改密 | PASS | TeacherPortal.test_01 |
| 重置密码、禁用账号 | PASS | TeacherPortal.test_02 |
| 教师后台 POST 缺少有效 CSRF 返回 403 | PASS | TeacherPortal.test_03 |
| Hub 重启后, 已运行的 Notebook 仍可完成 OAuth 回调 (回归: 之前返回 500) | PASS | HubRestartResilience.test_01 |
| 服务重启(portal/jupyterhub/nginx/postgres)后恢复 | PASS (手工验证) | 重启后首页与 Hub 登录均 200; a.txt 仍在 |
| 两个独立学生账号同时在线 | PARTIAL | 两个账号均启动过容器(test_09), 未做并发压测 |
| 统一认证 "学生只登录一次" (门户与 Hub 之间 SSO) | NOT DONE | 当前为两次登录(门户一次、Hub一次), 账号来源统一为门户数据库; OAuth SSO 列入后续 |
| 批量导入学生 (CSV/Excel) | NOT DONE | 仅 CLI 单个添加 |
| Alembic 迁移 | NOT DONE | 当前 create_all |
| 账号审计日志页面 | NOT DONE | 写入 audit_logs 表, 无界面 |

## 已发现并修复的缺陷 (均由测试暴露)
1. Hub 的 base_url 误设为 /hub/ 导致登录页 405 → 改为默认 `/`.
2. Hub 无允许名单导致 "not allowed" → `allow_all=True` (授权在门户侧完成).
3. 卷路径使用 DockerSpawner 转义名 `stutest-5fa`, 产生 root 所有的错误目录 → 改用 `{raw_username}`, 并在 pre_spawn 钩子校验用户名。
4. 限流按 Nginx 内网 IP 计数, 全校共享一个桶 → 门户信任 X-Forwarded-For; IP 阈值 50/5min, 账号阈值 5/5min。
5. 在 Hub 外部 `docker stop` 学生容器会导致 Hub 记录陈旧 (503) → 测试改为经 Hub API 停止; 列入已知问题。
6. 测试用错 cgroup 字段 (NanoCpus) → 改为 CpuQuota/CpuPeriod (2 核 = 200000/100000)。

7. **学生报告的 OAuth 500 (2026-11-28 02:41)**: 根因是 Hub 容器重启后 IP 变化 (172.18.0.4 → .5), 已运行的 Notebook 缓存了旧 Hub API 地址, 回调时连接失败 → 500。修复: 网络改为固定子网 172.28.10.0/24, Hub 固定 172.28.10.10, `hub_connect_ip` 使用该地址。回归测试 HubRestartResilience 通过。注意: 回归测试是在修复后运行的, 未在修复前复现验证。

## Phase 1 补充 (入门说明 Notebook)
| 验收项 | 状态 | 证据 |
|---|---|---|
| 欢迎 Notebook 通过 nbformat 校验 | PASS | 容器内 nbformat.validate |
| 欢迎 Notebook 全部单元格可执行 | PASS | nbclient 执行 9 个单元格 |
| 学生首次启动自动放入 work 目录 (只放一次) | PASS | itest_a 目录含 00_欢迎使用.ipynb; 集成测试 test_08 |

## Phase 2 (部分): GPU 镜像
| 验收项 | 状态 | 证据 |
|---|---|---|
| notebook-gpu 镜像构建 (torch 2.14.1+cu130, torchvision 0.29.1+cu130, 版本锁定) | PASS | docker/notebook-gpu/Dockerfile |
| 容器内 torch.cuda.is_available() 为 True, 识别 RTX 3080 | PASS | reports/phase2/gpu_torch_check.txt |
| GPU 上矩阵乘、CNN 前向(输出 8x24x50x50)、反向传播 | PASS | 同上 |
| Hub 按 GPU 准入/排队启动 GPU 环境 | NOT DONE | Phase 2 后续 |
| GPU 显存/利用率监控页 | NOT DONE | |
| GPU 并发压测 | NOT RUN | |

## 统一 Notebook 镜像 (ai-contest-notebook:stable), 按指令 2026 统一 GPU 架构
| 验收项 | 状态 | 证据 |
|---|---|---|
| 同一镜像不分配 GPU 正常启动 (CPU 模式) | PASS | reports/phase2/env_cpu_mode.txt; test_unified_env.test_03 |
| 同一镜像分配 GPU 正常启动 (GPU 模式) | PASS | reports/phase2/env_gpu_mode.txt; test_04/05 |
| Pandas/NumPy/OpenCV/NLTK 两种模式可运行 (NLTK 离线) | PASS | env_check: libs-import, nltk-offline, opencv |
| PyTorch 自动选择 CPU/CUDA; 模型与张量同设备 | PASS | env_check: torch-device-select, torch-same-device |
| GPU 模式 CNN 训练/保存/加载/预测 | PASS | env_check cnn-train-save-load-predict device=cuda (冒烟规模: 256 样本 1 轮, 0.19s; 非性能基准) |
| CPU 模式小型 CNN 快速训练 | PASS | env_check device=cpu (64 样本 1 轮) |
| 切换资源配置后学生文件保留 | PASS | test_06_mode_switch_keeps_files |
| 欢迎 Notebook 在 CPU/GPU 模式可执行 (12 单元格) | PASS | reports/phase2/welcome_notebook_check.txt |
| GPU 权限由教师配置 (门户按钮 + CLI set-gpu) | PASS (CLI 与 API 已测; 网页按钮未单独自动化) | test_unified_env test_04 依赖 DB 标记 |
| GPU 并发上限 (默认4) 准入控制 | PASS (单元测试) | tests/unit/test_gpu_slots.py 5 项 |
| GPU 满时普通 Notebook 仍可用 (CPU 回退) | PASS (代码路径) / NOT RUN (真实满载) | hub/jupyterhub_config.py _choose_device; 需压测验证 |
| 多学生 GPU 并发压测 / 显存占用实测 | NOT RUN | 需 4 个 GPU 学生同时启动的压测 |
| 显存监控页面 | NOT DONE | 仅有 GpuSlots.status() 计数 |
| 空闲回收 (idle culler, 3600s) | PARTIAL | 服务已注册并通过 API 认证; 未做回收实测 |
| 考试期间保护实验环境不被回收 | NOT DONE | |
| 评分容器默认不分配 GPU | NOT DONE | 评分沙箱属于 Phase 5 |

## 未执行 / 阻塞
- GPU 容器内 PyTorch CUDA 训练: NOT RUN (Phase 2)
- 样题 Notebook、题库、考试、评分沙箱、压力测试、备份恢复、离线部署: NOT RUN

## Sprint 1 (2026 冲刺版)
| 验收项 | 状态 | 证据 |
|---|---|---|
| 学生登录后自动下发学生组样题模块三 (只补缺, 不覆盖) | PASS | tests/integration/test_releases.py (4 项) |
| 教师答案不进入 Hub 镜像与学生目录 | PASS | test_releases.test_03; tools/check_release_leak.py |
| 模块三学生版 8 空, 无答案泄露 | PASS | reports/sprint1/m3_quality_gate.txt |
| 模块三学生版用教师答案填空后可运行, 输出与教师版一致 | PASS | 同上 |
| 模块三教师版干净内核执行 (卡号 1234 5678 9012 3456) | PASS | teacher_resources/.../教师答案.ipynb 输出 |
| 回归 (unit 5 + phase1 14 + unified 7 + releases 4) | PASS 30/30 | reports/sprint1/regression_unittest.log |
| 模块三 L0/L1/L2/L4 版本 | NOT DONE | |
| 模块一 / 模块二 / 职工组 / Day01-26 / 300 题 / 模拟赛 | NOT DONE | |

## 学生组模块一 (样题流程版 A)
| 验收项 | 状态 | 证据 |
|---|---|---|
| 53 处空位 (与 PDF 代码补全点一致) | PASS | reports/sprint1/m1_quality_gate.txt |
| 学生版无答案泄露 (修复 1 处: 步骤4 Markdown 中的公式) | PASS | 同上 |
| 填空后可运行, 输出与教师版一致 | PASS | 同上 |
| 教师版干净内核执行 (41 单元格, 10 张图) | PASS | teacher_resources/.../教师答案.ipynb |
| 下发到学生 work 目录 + 质量门纳入回归测试 | PASS | reports/sprint1/releases_integration.log (6 项) |
| 工程规范版 B | NOT DONE | |
| Level 0/1/2/4 版本 | NOT DONE | |
| 数据为合成数据 (未使用官方 Telco 数据集) | 已声明 | 数据生成器 tools/build_telco_m1_data.py |

## JupyterLab 中文界面 (默认 zh_CN)
| 验收项 | 状态 | 证据 |
|---|---|---|
| 语言包 jupyterlab-language-pack-zh-CN==4.5.post3 安装到学生镜像 | PASS | tests/integration/test_locale.py test_01 |
| 默认语言为 zh_CN (overrides.json 修改插件 @jupyterlab/translation-extension:plugin 的 locale 默认值) | PASS | test_02 (有效值 = 用户设置, 否则 schema 默认值) |
| 服务器列出 zh_CN 翻译, 且 zh_CN 翻译包含中文界面字符串 | PASS | test_03, test_05 |
| 回归 37 项 (unit + phase1 + unified + releases + locale) | PASS | reports/sprint1/regression_with_locale.log |
| 浏览器中实际截图核对界面文字 | NOT RUN | 无可用浏览器自动化环境, 仅验证服务端配置与翻译包 |
| JupyterHub 登录页中文化 | NOT DONE | JupyterHub 6.2 镜像内无 zh_CN 翻译资源, 登录页仍为英文 (已在 KNOWN_ISSUES 记录) |

## 单点登录 (学生只登录一次)
| 验收项 | 状态 | 证据 |
|---|---|---|
| 门户登录后打开 /hub/ 无需再输入 Hub 密码 | PASS | test_phase1.hub_login (门户登录) + test_gateway_security.test_05 (Hub 登录页无密码表单) |
| 未登录访问 /hub/ 与 /user/ 被转到门户登录页 | PASS | test_gateway_security.test_01 |
| 伪造 X-Remote-User (匿名) 无效 | PASS | test_02 |
| 已登录学生伪造他人身份无效 | PASS | test_03 |
| 学生容器直连 Hub 端口, 无密钥/错误密钥无法登录 | PASS | test_04 |
| 门户登出后, 原 Notebook 访问失效 | PASS | test_06 |
| 回归 43 项 | PASS | reports/sprint1/regression_sso.log |
| 教师/服务 API (Token) 不受门户校验影响 | PASS | 测试 tearDown 中的 stop_via_hub 使用 API Token |
| GPU 权限变更即时生效 | NOT DONE | 需重新登录 (KNOWN_ISSUES 21) |

## 账号删除与管理员改密码
| 验收项 | 状态 | 证据 |
|---|---|---|
| 管理员可在网页删除任意账号 (确认提示, 删除后无法登录) | PASS | tests/integration/test_admin_accounts.py test_10 |
| 教师不能删除教师或管理员 | PASS | test_11 |
| 不能删除当前登录的账号 | PASS | test_12 |
| 管理员修改自己的密码 (需原密码, 改后旧密码失效) | PASS | test_13 |
| 导航栏提供"修改密码"入口 | PASS | test_14 |
| 删除账号时学生工作目录保留 | PASS (设计) | 删除接口不删除 data/users/* |
| 删除后已运行的 Notebook 停止 (服务器立即停止) | NOT DONE | 仅阻断门户访问 (auth_request), 容器在空闲回收 (默认 3600 秒) 后停止 |

## V0.2历史快照（后续状态见文末V0.3章节）

本节及下方此前“Day03–Day09 NOT DONE / 165题”行是在课程/题库扩充之前记录的历史验收，不表示当前状态。当前以文末“V0.3 follow-up final state”与`reports/v03/acceptance_matrix.md`为准。

## 模块一专项训练 Day01 / Day02 (2026 冲刺版)
| 验收项 | 状态 | 证据 |
|---|---|---|
| Day01/Day02 讲解可从干净内核执行 | PASS | reports/course/ 与 tools/execute_notebook.py |
| 填空质量门 (9 / 10 空) | PASS | check_notebooks, 6/6 项各一次 |
| 实训 (5 / 6 空) 与限时测试 (6 空) 质量门 | PASS | check_notebooks |
| 错误修复 5+5 个错误, 错误真实报错、修正后通过 | PASS | check_bugfix.py |
| 跨文件答案泄露检查 | PASS | check_course_release.py |
| 学生登录后自动获得课程文件, 不含教师材料 | PASS | test_course_day.py 01-03 |
| 学生首页显示 9 天课程表 (Day01/02 已发布) | PASS | 人工 HTTP 检查 (临时账号, 已删除) |
| 回归: releases 4 + gateway 6 + course 5 | PASS | reports/course/regression.log |
| Day03–Day09 课程 | NOT DONE | |
| 165 道专项练习 (NumPy 25 / Pandas 80 / Matplotlib 20 / Seaborn 20 / sklearn 20) | NOT DONE | 当前仅 Day01/02 内的练习 |
| 每天 30 分钟限时测试 | PARTIAL | 仅 Day01、Day02 各一份 |
| 模块一三套变式 (银行、电商) 与 1 套无提示模拟版 | NOT DONE | |
| 教师答案 与 学生资源隔离 | PASS | test_course_day.py 02-03 |

---

# 2026-11-28 冲刺轮 (P0 安全 + Day03–Day09) 验收

## P0 安全
| 验收项 | 状态 | 证据 |
|---|---|---|
| 课程下发不跟随符号链接 (父目录/根/文件三处注入均不越界) | PASS | tests/unit/test_seeding_security.py (15 项 OK) |
| 已存在文件不覆盖、被删课程可重新领取、并发下发安全、下发日志可查 | PASS | 同上 |
| manifest 越界与校验和篡改被拒绝 | PASS | 同上 + tools/publish_course.py check |
| nginx 覆盖客户端伪造的 X-Portal-Role | PASS | tests/integration/test_session_security.py |
| 强制改密对所有门户页面 + Hub 入口生效 | PASS | 同上 (whoami 401 + password 网关) |
| 改密/重置/禁用/改角色后旧会话立即失效 | PASS | 同上 (session nonce) |
| 退出门户同时清除 Hub Cookie | PASS | 同上 |
| 公网 HTTPS 才加 Secure Cookie, 局域网不受影响 | PASS | 同上 |
| teacher_resources/ 不再进入 Git (新提交) | PASS | .gitignore + git rm --cached |
| 历史中的旧答案已清除 | NOT DONE | 需改私有仓库或历史改写, 见 docs/SECURITY.md |
| 学生容器网络隔离 (不可达 postgres/hub) | NOT RUN | 现网可用但未写测试 |

## 课程质量门 (每天 9 项, 全部在 ai-contest-notebook:stable 镜像内实跑)
命令: `python3 tools/courses/run_gates.py <发布ID>` → reports/courses/<发布ID>_gates.{log,json}

| 发布 | 空数 (03/04/05/07/08) | 错误修复 | 结果 |
|---|---|---|---|
| day01-numpy-v1 | 9 / - / - / 5 / 6 | 5 | PASS (当日记录) |
| day02-pandas-v1 | 10 / - / - / 6 / 6 | 5 | PASS (当日记录) |
| day03-data-cleaning | 6 / 6 / 5 / 6 / 6 | 5 | PASS (检查脚本升级后重跑) |
| day04-boolean-iqr | 5 / 6 / 5 / 5 / 6 | 5 | PASS (重跑) |
| day05-feature-engineering | 5 / 6 / 5 / 6 / 6 | 5 | PASS (重跑) |
| day06-matplotlib | 6 / 6 / 5 / 5 / 5 | 5 | PASS |
| day07-seaborn | 6 / 9 / 5 / 6 / 6 | 5 | PASS |
| day08-sklearn | 7 / 7 / 6 / 8 / 6 | 5 | PASS |
| day09-module1-mock | 9 / 10 / 9 / 14 / 17 | 5 | PASS |

每份都含: 填空数正确、教师版无空、空位无答案泄露、学生填空版可运行、教师答案版干净内核可运行、
填空输出与教师输出一致、错误修复每题真实报错、讲解与教师演示可执行、跨文件无答案泄露。

## 集成回归 (真实运行的 compose 栈)
命令: `sg docker -c "python3 -m unittest tests.integration.test_course_day tests.integration.test_releases
tests.integration.test_gateway_security tests.integration.test_session_security tests.integration.test_locale"`
结果: **Ran 31 tests ... OK**

| 验收项 | 状态 |
|---|---|
| 学生登录后自动获得 Day03–Day09 学生文件 | PASS |
| 学生目录/镜像内均无教师答案 | PASS |
| 已存在账号 backfill 补齐 (抽查目录齐全, 属主uid 1000；账号标识不在报告中记录) | PASS |
| 教师答案仅在宿主机 teacher_resources/ (Hub/Portal 容器不可见) | PASS |
| 课程发布不需要重建镜像 (只读挂载 curriculum) | PASS |
| GPU 训练/推理相关测试 | BLOCKED (宿主机 GPU 被本机 AI 项目占用, 未重复运行) |
| 门户学生首页显示 Day01–Day09 已发布 (按 manifest) | PASS (代码按 manifest 渲染; 人工浏览确认 Day03–Day09 已发布) |


## V0.2历史：165 题在线题库初版 / 门户集成
| 验收项 | 状态 | 证据 |
|---|---|---|
| NumPy25/Pandas80/Matplotlib20/Seaborn20/sklearn20 配额、唯一题号 | PASS | tests/integration/test_practice.py::test_01_counts_and_shape |
| 165 题在学生镜像内实际执行，输出/补全答案校验 | PASS | tools/check_question_bank.py: `165 题; 失败 0; 未运行 0` |
| 错误答案反向测试 (故意改错 pd-34) 必须触发失败 | PASS | test_practice.py::test_03_validator_actually_catches_a_wrong_answer |
| 学生登录、题单 165 行、题页可打开 | PASS | test_practice.py |
| 提交错答案→错题本出现→提交参考答案→错题移除 | PASS | test_practice.py::test_03_wrong_then_right_and_mistake_book |
| output 题代码显示、blank 题提交前不暴露答案 | PASS | test_practice.py::test_05_answer_is_not_in_code_before_submit |
| 教师练习统计页面 | PASS | test_practice.py::test_01_teacher_sees_stats_and_student_cannot |
| 在线练习集成组 | PASS | `Ran 9 tests ... OK` |
| 混合课程/会话/门户综合回归 (最后尝试) | NOT PASS | 35 tests; 3 errors/failures: 两次 notebook 503 ECONNREFUSED (启动期), 详见 KNOWN_ISSUES #39; 之前一轮 40 tests OK |
| GPU mode-switch test | BLOCKED | GPU slot 正被活跃 Notebook 占用, 收到 cpu-fallback; GPU 单测不可作为本轮验收 |

---

# V0.3 stability / OpenCV / PyTorch validation (2026-11-28)

## Baseline & host guard
- Baseline recorded at `reports/v03/baseline.md`; current snapshot at `reports/v03/host_resources.json`.
- Current root disk is 95.38% including reserved blocks (~23.6GB user available); 62GiB memory, ~60GB MemAvailable; RTX3080 snapshot ~11.9GB free.
- No image/volume/cache deletion, Docker prune, disk migration, student container stop, public repo visibility change, or real credential rotation was performed.
- LAN `/healthz`: 200; public HTTPS `/healthz`: 200 (rechecked after service changes).

## Notebook readiness / resource admission
- Hub `/hub/health` reports healthy; nginx starts after Hub/Portal healthchecks.
- `/user/` startup upstream 502/503/504 is transformed into a Chinese 3-second retry page. Hub spawn 500 resource refusal is transformed into Chinese “Notebook没有启动” guidance.
- A controlled disposable student test at current disk usage got the admission refusal before DockerSpawner created a new server. Teacher resource status snapshot wrote `disk_critical=true`, disk=95.38%, CPU short sample, Docker counts. Disposable test account was deleted.
- CPU/memory/disk/GPU monitor logic: `tests.unit.test_resource_monitor` 5/5 PASS; `test_gpu_slots` + `test_seeding_security` combined 16/16 PASS in preceding unit run. Direct GPU telemetry probe returned RTX 3080 12GiB, ~11.9GiB free, 0% util. GPU probe is an ephemeral non-privileged, no-network, read-only-lower-root container; no full VRAM isolation claim.
- GPU mode switch integration `tests.integration.test_unified_env`: a complete 7/7 PASS was observed before root disk reached critical. Current retry is BLOCKED by intended disk gate; do not lower safety threshold merely to make the test pass.
- The full mixed integration group produced `Ran 40 tests ... OK` before the latest critical disk crossing. A subsequent run at critical disk was blocked at resource admission. See `reports/v03/notebook_startup_regression.md`; historical 120s per-user API readiness failure is documented, not declared fully solved.

## OpenCV Day10–Day13

| Release | Full quality gate | Report |
|---|---|---|
| day10-opencv-basics | PASS (9/9) | `reports/courses/day10-opencv-basics_gates.json` |
| day11-opencv-morphology | PASS (9/9) | `reports/courses/day11-opencv-morphology_gates.json` |
| day12-opencv-contours-template | PASS (9/9) | `reports/courses/day12-opencv-contours-template_gates.json` |
| day13-opencv-card-digits | PASS (9/9) | `reports/courses/day13-opencv-card-digits_gates.json` |
| New OpenCV bank | PASS | 50题、0失败：`reports/v03/opencv_bank_validation.log` |

Each day generated student/teacher versions using current daykit, validated answer fill execution, fixed-code behavior, clean-kernel lesson/demo and cross-file leak checks, then was published. Synthetic images are declared fictional; Day13 algorithm performs actual contour/ROI/template matching on multiple generated strings.

## PyTorch Day14–Day19 / sample Module2

| Release | Full quality gate | Report |
|---|---|---|
| day14-pytorch-tensor | PASS (9/9) | `reports/courses/day14-pytorch-tensor_gates.json` |
| day15-pytorch-dataset | PASS (9/9) | `reports/courses/day15-pytorch-dataset_gates.json` |
| day16-pytorch-cnn | PASS (9/9) | `reports/courses/day16-pytorch-cnn_gates.json` |
| day17-pytorch-training | PASS (9/9) | `reports/courses/day17-pytorch-training_gates.json` |
| day18-pytorch-save-eval | PASS (9/9) | `reports/courses/day18-pytorch-save-eval_gates.json` |
| day19-pytorch-predict | PASS (9/9) | `reports/courses/day19-pytorch-predict_gates.json` |
| New PyTorch bank | PASS | 70题、0失败：`reports/v03/pytorch_bank_validation.log` |
| sample-student-m2-v1 | PASS (8 checks) | `reports/v03/sample_student_m2_validation.json` + `.log` |

Student sample notebook was actually clean-kernel executed with CUDA on RTX 3080; output records `device=cuda`, 2 epochs, finite losses, state_dict save/load and 8 separate generated test images. A separate clean CPU execution also completed and is logged in `reports/v03/sample-m2-teacher-cpu.log`. Synthetic validation 6/7 and test 6/8 are generated-icon results only, not real-weather performance claims. Weights exist, load with `weights_only=True`, and two official-task-compatible filenames contain equivalent tensors.

## Practice system
- Bank DB count after explicit refresh: 285.
- Full question bank in notebook image: 285 questions, 0 failed/0 not run (`reports/v03/full_question_bank_validation.log`).
- `tests.integration.test_practice`: 9 tests PASS after 285 bank and resource-view changes (portal routes, wrong/right/mistake workflow, teacher-only status, bank check).
- Three hundred total remains PARTIAL (285/300); NLTK 15 not built. Practice-mode state machine, hints, AST grading and spaced review remain NOT IMPLEMENTED.

## Not implemented / blocked
- 180-minute full exam and formal exam security: NOT RUN / NOT IMPLEMENTED (`reports/v03/exam_validation.md`).
- Module1 Telco/Bank/E-commerce 45–60-blank variants: NOT RUN.
- UUID account migration, network partition, full role/token revocation: NOT RUN/PARTIAL.
- Private repo/history scrubbing and real credential rotation: BLOCKED on administrator action.
- Docker/DATA_DIR disk migration: plan only, BLOCKED on administrator approval.

## V0.3 follow-up final state (current host waterline; see reports/v03)

- `day10-opencv-basics` through `day19-pytorch-predict`: all ten latest full reports show 9/9 PASS. Each manifest record has PASS, quality report SHA256, release tree checksum, notebook image ID and execution time. Verify with `python3 tools/publish_course.py --check`.
- `sample-student-m2-v1`: full package checker 8/8 PASS, CUDA notebook execution observed on RTX3080 and a separate CPU clean-kernel run passed. `manifest.json` package-local file hashes and student release manifest checksum match. Synthetic dataset only.
- Question bank at current state: 285 questions (142 output/143 blank); full validator 0 failed/0 not run. OpenCV 50 and PyTorch 70 isolated validator runs each 0 failed.
- Resource monitor unit suite plus GPU slots/seeding: 21 tests PASS after CPU utilization, Docker container stats and fail-closed disk update. Portal practice integration `tests.integration.test_practice`: 9 PASS after 285 bank, Module2/3 links and teacher resource page.
- Full 40-test mixed course/session/practice integration previously passed before disk crossed 95%; current host at 95.38% so new notebook starts are intentionally denied. The latest unified GPU rerun fails at admission on critical disk and is recorded BLOCKED, not treated as GPU malfunction. Existing student notebook(s) were left running.
- Controlled spawn refusal with disposable account produced Chinese Hub resource error; account deleted; latest resource snapshot is JSON-readable and visible to teachers. No Docker prune, migration, production data deletion, real student password change, repo visibility change or history rewrite was done.
- Remaining NOT RUN: Day20 separate course quality package (the student sample package was validated), full 180-minute examination, Module1 Bank/E-commerce variants, Day21/22 NLTK, UUID history migration, strict network isolation, spaced review and reaching 300 questions.

## V0.3 full-report binding for earlier Module1 releases
After adding report metadata (`release tree SHA256`, test report SHA256, execution time, notebook image ID), Day01–Day09 full course gates were re-run sequentially and all report `PASS` (9/9); their manifest entries were updated to bind the matching current report and release checksum. `tools/publish_course.py --check` validates all 22 published release checksums.

## 用户要求的98%磁盘准入阈值调整
- PASS：资源监控单元测试6项，包括96%允许启动并预警、98%拒绝启动。
- PASS：Hub实际环境变量`DISK_CRITICAL_PERCENT=98`，实测使用率95.64%、critical=false；Hub healthy。
- PASS：`tests.integration.test_unified_env.UnifiedEnv.test_06_mode_switch_keeps_files`（隔离测试账号，CPU→GPU及文件保留）。

## V0.4 阶段测试
- PASS: `python3 -m unittest tests.unit.test_resource_monitor tests.unit.test_gpu_slots tests.unit.test_seeding_security`，23项。
- PASS: `tests.integration.test_practice` + `tests.integration.test_unified_env.UnifiedEnv.test_06_mode_switch_keeps_files`，11项：课程详情、错答不泄露、伪造反馈拒绝、空格敏感、显式自学查看、CPU→GPU文件保留。
- PASS: 最后一次Hub重建后独立GPU模式切换单项。
- BLOCKED: 未找到项目`.venv`、Playwright与浏览器；未安装宿主依赖，浏览器自动化和截图未运行。
- NOT RUN: 大并发/异常退出/断网、教师上传、正式模拟考试、UUID迁移与网络隔离；不得据此声称V0.4完成。

## V0.4 续做验收
- PASS：Portal PostgreSQL备份`pg_dump -Fc`，归档非空且权限600；`pg_restore --list`可解析（仅目录核验，不是实际恢复测试）。
- PASS：`tests.unit.test_course_materials`及资源/GPU/下发测试合计26项：大小/类型与路径校验、两类课件权限列表、PPTX结构及哈希。
- PASS：`tests.integration.test_course_materials tests.integration.test_practice`共12项：临时教师上传公开/私有PDF，学生读取私有404、公开200、学生上传403；教师任务布置与人工确认，学生无权限确认；提示和复习队列。
- NOT RUN：课件PDF浏览器渲染、PPTX真实办公软件打开、数据库恢复演练、账号UUID迁移及180分钟考试。

## V0.4 本次继续验收
- PASS：`tests.integration.test_practice tests.integration.test_course_materials` 共13项；覆盖25题分页、同知识点变式复测、提前复测拒绝、原题不推进、教师去重统计、无答题学生、同名账号重建后新练习页面不泄露旧反馈，以及课件访问隔离。
- PASS：`tests.unit.test_course_materials tests.unit.test_resource_monitor tests.unit.test_gpu_slots tests.unit.test_seeding_security` 共26项。
- PASS：当前Portal数据库pg_dump自定义归档，独立`--network none`/tmpfs PostgreSQL内`pg_restore --exit-on-error`真实恢复；恢复点用户12、题目285、旧提交97、新行为63、复习26、任务6（仅备份时刻）。
- PASS：Portal课件卷只读归档，恢复到隔离临时目录后逐文件SHA256及文件清单一致。归档与数据库快照非跨介质原子一致。
- NOT RUN：跨1/3/7天实时时钟测试、教师调复习间隔、完整UUID/Hub/工作目录迁移、考试提交与严格考试隔离。详见`reports/v04/review_progress_restore.md`。

## V0.4 作业提交与180分钟练习模拟考试（本轮）
- PASS: `python3 -m unittest discover -s tests/unit` 34项（新增`tests/unit/test_submissions` 4项：版本不可覆盖+只读权限、Notebook格式/唯一文件名校验、每用户配额、路径穿越拒绝、快照SHA256篡改/缺失检测；新增`tests/unit/test_timeutil` 4项：UTC存储→北京时间显示、教师输入解析为UTC、非法格式拒绝）。
- PASS: `tests.integration.test_phase1 test_session_security test_course_day test_practice test_course_materials` 共43项（须在仓库根目录运行；`test_session_security`需`PYTHONPATH=tests/integration`）。
- PASS: 批量作业与截止计时用例：一次给2名学生布置同一课程（各自只见自己的任务，任务ID不同）；教师列表按北京时间显示截止；已过截止时间与`practice_exam`填固定截止均返400；把某学生任务`due_at`改到过去后该生提交返409且页面隐藏提交表单，另一学生提交200。
- PASS: 新增作业/考试HTTP集成用例：临时教师+学生布置作业→上传`.ipynb`+PNG→下载v1→再提交生成v2且v1旧快照内容不变→第二个学生访问该作业与快照文件均404→教师下载/人工评分87.5→`/teacher/assignment-grades.csv`含该分数；`python -m app.cli verify-assignments`先返`PASS`，向已存快照文件追加一字节后返`FAIL`并打印`MISMATCH`。
- PASS: 180分钟练习模拟计时为服务端状态：`deadline_at-started_at`=10800秒（误差≤2秒）；`docker restart ai-contest-lab-portal-1`后deadline不变且学生会话仍可访问作业页；把会话deadline改到过去后再提交返409。
- PASS: 新增表前`pg_dump -Fc`备份（权限600）并在`--network none`的tmpfs PostgreSQL中`pg_restore --exit-on-error`真实恢复，计数users=12/questions=285/含`%v04%`表7；另归档`assignment_files`与`course_materials`卷（`tar -tf`可读）。数据库与卷备份非跨介质原子一致。
- FAIL: `tests.integration.test_unified_env`的`test_04/05/06`（GPU学生拿到GPU、CUDA环境自检、CPU→GPU模式切换）。原因：宿主GPU被其他项目`/home/wubin/Strata/engine/strata`占用11794MiB，可用显存16MiB<2048MiB门槛，Hub日志记录`device=cpu-fallback`，属设计内降级；其余4项PASS。GPU空闲后需重跑。
- NOT TESTED（代码已实现但无自动化覆盖）：课程release校验和变化后拒绝开始/提交；作业截止时间(`due_at`)过期拒绝；同一提交多次评分在CSV中的展开行为；Notebook单元格上限5000的实际大文件行为。
- NOT RUN/NOT IMPLEMENTED: 正式保密考试所需隔离工作目录、自动抓取Jupyter最新保存Notebook、idle-culler考试豁免、考试审计；提交快照保留/配额回收策略；Playwright截图与两种分辨率。

## V0.4 外部 IDE 连接（JupyterHub 原生 Token，本轮）
- PASS：`python3 -m unittest discover -s tests/unit` 共54项，其中新增`tests/unit/test_ide_auth.py` 20项（Authorization/Bearer/Jupyter/legacy `Access-Token`解析、URL Token识别、Token形状拒绝且不问Hub、Hub不可达fail-closed返503、未知Token返401不匿名、禁用/未改密账号拒绝、管理员Token拒绝、本人/他人路径、可启停自己容器、不得铸Token、5秒缓存只查一次Hub）。
- PASS：`tests/integration/test_ide_token.py` 3项，真实链路nginx→Portal→`/internal/notebook-auth`→Hub Token校验→学生Notebook容器：①本人Token读写Contents、启动kernel、WebSocket `channels`升级101、撤销后立即401、URL Token返401 `URL_TOKEN_DENIED`且nginx/Hub/Portal日志均无明文（查询串显示`token=[hidden]`）、他人Hub API 403 `SCOPE_DENIED`；②禁用与未改密账号的Token返`ACCOUNT_DISABLED`/`PASSWORD_GATE`；③客户端自带的`X-Remote-User`/`X-Portal-*`无法伪造身份。
- PASS（手工探针，未写成自动化）：`IDE_ENABLED=0 docker compose up -d portal`后Token返403 `IDE_DISABLED`，同一浏览器`/user/<self>/lab`、`/user/<self>/api/contents`、`/student/`仍200，恢复默认后Token重新200；`/student/connect`页面200并显示本人服务器地址与VS Code/PyCharm步骤。
- PASS（回归）：`test_phase1`14、`test_session_security`8、`test_gateway_security`6、`test_locale`5、`test_admin_accounts`14、`test_releases`6、`test_practice`11、`test_course_materials`4、`test_course_day`6，共74项，全部OK。`test_session_security`的强制改密用例已按新语义更新：被拦学生落到`/password`页（200且含“修改密码”、不含JupyterLab `data-main`），不再用“非200”当断言。
- FAIL/BLOCKED：`test_unified_env`的`test_04/05/06`仍因宿主GPU被`/home/wubin/Strata/engine/strata`占用（16MiB可用<2048MiB门槛）降级CPU，其余4项PASS；未停止其他项目进程（KNOWN_ISSUES #45）。
- PASS（顺带稳定性修复）：`hub/jupyterhub_config.py`资源快照发布改为锁+`tempfile.mkstemp`唯一临时文件+原子改名，`OSError`只告警不再中断spawn；修复前Hub日志可复现`FileNotFoundError: latest.json.1.tmp`导致该次spawn失败，修复后该traceback消失。
- NOT RUN：真实VS Code（Jupyter扩展）与PyCharm Professional客户端连接；`ADMIN_TOKEN`端到端（本部署Hub无admin角色Token，见KNOWN_ISSUES #52）；`IDE_ENABLED=0`的自动化用例。详见`reports/v04/ide_token.md`。

## V0.4 界面排版与静态资源修复（本轮）
- 根因确认：门户从未挂载 `StaticFiles`，`/static/app.css` 一直返 FastAPI 的 `404 {"detail":"Not Found"}`（22字节JSON）。即样式文件在仓库里但浏览器从未加载，页面呈现为纯文字+链接属实际问题而非风格偏好。修复后 `curl` 返 `200`、9305字节，页面链接带 `?v=<mtime>` 版本号（无 CDN、无外链字体/图标）。
- PASS：`python3 -m unittest discover -s tests/unit` 54项。
- PASS：集成 77 项全 OK（仓库根目录、`sg docker -c` 运行）：`test_phase1` 14、`test_session_security` 8、`test_gateway_security` 6、`test_locale` 5、`test_admin_accounts` 14、`test_releases` 6、`test_practice` 11、`test_course_materials` 4、`test_course_day` 6、`test_ide_token` 3。
- PASS：新增 `tools/ui_smoke.py` 登录冒烟：16 个页面 + `/static/app.css` 全部 200，无 Jinja 异常、无 5xx、无模板错误文案。
- FAIL→已修（本轮内发现并修好，非测试误报）：`practice_mistakes.html` 误用上下文变量名 `mistakes`（实为 `rows`）且引用不存在的 `mastered` 字段，`test_practice.test_03` 当场 FAIL；已按 `main.py` 真实上下文改回。
- 测试改动（仅此一处，语义未弱化）：`test_course_materials` 定位教师练习统计行的正则原把整行标签排版（`<tr><td>…</td><td>2</td><td>1</td>`）当契约，UI 加 `class="num"` 与换行后必碎；改为按列序匹配 `<td>学生</td>\s*<td[^>]*>(\d+)</td>\s*<td[^>]*>(\d+)</td>`，仍断言数值为 2 次提交 / 1 道不同题。另一处 `<li><span>文件名` 的排版断言未放宽，改回模板紧邻写法。
- NOT RUN：浏览器实际观感/截图（宿主无 Playwright、Chromium），窄屏断点与 emoji 图标显示效果未做像素级核对（KNOWN_ISSUES #19 同一限制）；`test_unified_env` 本轮未重跑（GPU 仍被 `Strata` 占用，KNOWN_ISSUES #45）。详见 `reports/v04/ui_and_static_assets.md`。

## V0.5 起步：知识点注册表与NumPy交互实验（2026-11-29）
- PASS：`python3 -m unittest tests.unit.test_knowledge_registry -v`，5项；覆盖285道原题完整映射、稳定topic ID、答案/教师资源不泄露、无依据关联不编造、数据结构支持一题多知识点。
- PASS：`python3 -m unittest tests.unit.test_visual_lab_math -v`，8项纯JS算法测试；`node --check`两份交互JS通过。
- PASS：`python3 -m unittest discover -s tests/unit -v`，67项全OK（旧用例有既存ResourceWarning，测试结果仍OK）。
- PASS：`python3 tools/knowledge/build_registry.py`生成97个知识topic，285/285题关联；18个课程release引用全部有效。
- PASS：`python3 tools/visual_lab/check_numpy_parity.py`运行于已有Notebook镜像、`--network none`、1GiB/1CPU/64pids限制，与NumPy 2.2.6核对shape、切片、axis、reshape、NaN、筛选、argsort。
- PASS：Jinja 20个模板解析、Portal/JS模块`py_compile`/`node --check`及`git diff --check`。
- NOT RUN：集成HTTP路由、隔离开发栈、Playwright、GPU Notebook、判题、自动收卷、4人并发。仅本地纯算法+容器参考库，不等于浏览器验收。
- NOT RUN：DB dump恢复演练。本阶段未改数据库、未部署/重启生产栈。
- 其余V0.5验收见`reports/v05/acceptance_matrix.md`，仍PARTIAL/NOT RUN/BLOCKED；不得将首批映射或8个实验当V0.5全面完成。

## V0.5 教材素材入库与材料中心（续）
- PASS：两个学生PDF真实文件校验：pdfinfo为60页与123页，TOC通过pdftotext逐页确认；目录是PDF物理页区间。学生版SHA见`curriculum/materials/catalog.json`。
- PASS：Notebook包10本，共490 cells、240 code cells；既有学生镜像内逐本执行，使用网络关闭、4GiB、2 CPU、128 pids限制，报告cell总数与error outputs如下：25/0、49/0、73/0、49/0、41/0、73/0、33/0、49/0、57/0、41/0。此结果不等于单测NLTK外部语料所有分支。
- PASS：`tests.unit.test_material_library` 5项（catalog实际页码、PDF/Notebook SHA与大小、Notebook结构、路径穿越/符号链接、教师可见资源拒绝）。`tests.unit.test_knowledge_registry`现6项（新增材料章节引用有效性）。
- PASS：`python3 -m unittest discover -s tests/unit -v`最终73项全OK；Jinja 22模板解析、Python编译、Node语法检查与`git diff --check`均PASS。
- PASS：新建隔离Compose项目`ai-contest-v05dev`（独立PostgreSQL目录、独立数据和卷、独立网络、独立镜像`ai-contest-portal:v05dev`，只绑定开发副本curriculum，仅启动Postgres/Portal，localhost:18080；未接触生产数据库/Hub/用户目录）。健康检查200。
- PASS：`tools/materials/check_http.py`学生登录后访问隔离dev：匿名跳登录、材料目录、两本PDF页码reader、PDF inline+download、三个代表章节Notebook下载、未知材料ID404、目录无教师答案。该脚本拒绝除127.0.0.1:18080以外URL。
- NOT RUN：真实Firefox/Playwright截图、真实浏览器PDF阅读器滚动和手机适配；教师管理台、进度服务端同步尚未实现。

## V0.5 Portal生产增量部署（2026-11-29）
- PASS：部署前生产Postgres `pg_dump -Fc`备份`data/backups/portal_pre_v05_materials_20261129_025528.dump`（0600、115KiB、SHA256 `7185715a9ae3c08e37c4e8ce70be55b228a2a63683a137db85a4a77108b7ba95`）；`pg_restore --list`读出89项。实际恢复NOT RUN。
- PASS：旧Portal容器Image ID `sha256:963d8beca55088b44c647e7d5ad2ea878ba8b4a7bb2a79956090305c2d3bb13a`另存为tag `ai-contest-portal:rollback-v05-20261129_025528`。
- PASS：Portal-only构建并重建，未执行数据库迁移；Hub/nginx/Postgres不重建，已有`nb-stu03`仍运行。新Portal `sha256:d3f452c48d5bc813cb18714d44d6118d35ca41ae6dbdfee292423b86e4891680` healthy。
- PASS：生产本机和公网`/healthz`200；管理员只读HTTP检查材料目录/页/文件/PDF/Notebook、视觉实验index与8路由/静态JS/CSS均200；匿名材料/实验为303登录；公网材料匿名303、静态JS200。
- NOT RUN：Playwright/Firefox真实浏览器截图、IDE集成回归、V0.4全集成套件、4人并发、判题worker、考试收卷。部署仅含已验证Portal子集，不构成V0.5全功能验收。
- 完整备份/回滚细节见`reports/v05/deployment_smoke.md`；回滚仅需retag旧Portal镜像并重新创建Portal容器，不恢复DB（没有schema变更）。

## V0.5 图解课堂扩展、掌握看板、浏览器和四人测试（dev only，不部署生产）
- PASS：`python3 -m unittest discover -s tests/unit -v` 共97项；新加advanced visual math 16、40项路由/前端配置契约+控件shim测试、mastery service 7项。
- PASS：Node DOM shim逐项初始化40个实验，修改控件后计算结果均更新（40/40）；这不等于完整浏览器真实鼠标交互。
- PASS：`tools/visual_lab/check_advanced_parity.py`以`--network none`、2GiB/2CPU限制，在实际Notebook镜像里对照Pandas、NumPy、Scikit-learn、OpenCV和PyTorch关键算法；`check_numpy_parity.py`仍PASS。
- PASS：隔离dev HTTP登录后40实验页全200；student/teacher mastery显示账户范围与评分证据，学生访问teacher路径403，教师矩阵和详情200；材料服务回归PASS。
- PASS：Playwright 1.55.0/Chromium 140真实浏览器，9张截图：student home、materials、native PDF reader、40实验列表、Conv2d桌面交互、student/teacher mastery及390px材料/实验页。Conv2d输入变化后结果更新；mobile无横向溢出；console/pageerror无错误。截图均基于临时dev账号/合成fixture，无真实学生/密码/Token，见`reports/v05/screenshots/`。
- PASS（部分并发）：隔离完整Compose启动4个临时学生，4线程同步Portal登录、JHub启动、材料/交互/练习页面访问、np-02独立提交、Contents API；启动5.44–9.60秒，各API 200。临时个人文件相互不串号（cross-user 403）、读回一致，之后删除并通过Hub API停服。每Notebook瞬时约114MiB；非峰值/持续SLA测试。
- NOT RUN：四人同时代码自动判题/考试/自动收卷、长时负载/服务重启断网演练。因为这三个模块尚未实现，不能将部分四人测试称作完整任务验收。
- NOT RUN：真实Firefox/Safari、多OS视觉、教师实时投影/全屏演示及实验逐项真人教学评估。
- 生产保持不变：本轮没有重建生产Portal/HUB/Nginx/DB；新40实验、mastery看板代码仅在隔离dev镜像验收。生产当前仍为上一已部署Portal版本。

## V0.5 继续验收：40图解实验、Mastery、Playwright与四人部分并发（隔离dev，未部署生产）
- PASS：`python3 -m unittest discover -s tests/unit -v` 97项全通过；其中advanced lab数值16项、40项route/UI契约、mastery证据7项。
- PASS：Node UI shim对40实验默认值执行与控件变化重算均正常；并非完整浏览器验收。
- PASS：`tools/visual_lab/check_advanced_parity.py`真实库对照Pandas/NumPy/Scikit-learn/OpenCV/PyTorch关键算法；`check_numpy_parity.py` NumPy基础实验对照。
- PASS：隔离dev HTTP登录后40路由/资产200；Mastery student/teacher/detail按角色访问，服务端用仅属隔离测试库的临时PracticeAction/ReviewState验证证据和待复习状态。
- PASS：Playwright 1.55 + Chromium 140真实浏览器9张截图，重点桌面页、PDF reader、40实验目录、Conv2d改控件后输出变化、student/teacher mastery；390px窄屏无横向滚动；本次没有pageerror/console error。截图在`reports/v05/screenshots/`，fixture为隔离dev临时测试账号和合成练习记录。
- PASS（部分并发）：隔离全Compose中4学生同时SAML/Portal登录、spawn Notebook、访问教材/实验/练习并提交np-02、读取Contents；启动耗时5.44–9.60秒。各人工作目录独立，写入不同探针后同账号读回、跨账号访问403，探针清理，最后Hub API停止4个容器。
- PASS（有限资源快照）：各Notebook约113.9MiB，静止后CPU0.00–0.02%；MemAvailable约57GiB、GPU仅1MiB。为瞬时观察，不是峰值或长期压力SLA。
- NOT RUN：每个浏览器支持/手持设备、Firefox/Safari、真实课堂观察；无判题worker和Exam收卷，故四人判题/考试全链路NOT RUN。四人测试未在生产环境执行。
- 40实验/mastery新代码与截图只在隔离dev，**未更新生产**；生产仍为前一Portal镜像与8个NumPy实验。

## V0.5 AST表达式比较（尚非执行型自动判题）
- PASS：`tests.unit.test_grading` 4项；空格/单双引号等语法布局等价、字符串内部空格不折叠、现有题库所有blank答案命中、危险调用仅AST解析不执行且无副作用。
- 该变更仅让现有blank practice接受更合理的表达式等价写法；输出题仍精确比较。执行worker、容器隔离、队列、隐藏测试及错误中文反馈尚NOT IMPLEMENTED。

## V0.5继续阶段：40实验、Mastery、浏览器截图、AST与四人部分并发（dev-only）
- PASS：`python3 -m unittest discover -s tests/unit -v`，101项全部OK；增加Mastery service、高级实验数学、40目录/UI控制契约、AST非执行判分测试。
- PASS：40实验路由ID与前端配置一一对应；Node轻量DOM模拟对40实验默认计算及首个控件变化重算均通过（不代替真实浏览器行为）。
- PASS：`tools/visual_lab/check_advanced_parity.py`用离线、2GiB/2CPU容器对照Pandas、NumPy、Scikit-learn、OpenCV、PyTorch关键运算；`check_numpy_parity.py`基础算式也PASS。
- PASS：Mastery评分7项测试；隔离Postgres dev中利用非生产合成practice events进行学生/教师页面HTTP和权限验证；学生不能进teacher route，教师可看矩阵和个人详情。
- PASS：Playwright 1.55/Chromium 140实际浏览器冒烟与9张截图（桌面学生首页/教材/PDF/40实验/Conv2d/学生Mastery/教师Mastery，390px材料和实验）；无pageerror/console error；Conv2d控件改值后结果变；390px水平溢出0。账号/fixture只在独立开发库，截图无真实学生凭证；截图位于`reports/v05/screenshots/`。
- PASS（部分并发）：独立Full Compose中4个学生同时Portal登录、Notebook启动、教材/实验/练习、np-02提交及Contents API；4/4通过，启动5.44–9.60秒；个人文件读写隔离、跨用户403；探针文件清理且Notebook通过Hub API停止。
- PASS：填空AST结构等价比较，旧题bank blank答案保持命中，单双引号/布局差异被容忍、字符串内容空格不同不被折叠；恶意表达式只解析不运行。该功能在分支中，Portal未部署这一新增AST行为。
- NOT RUN：四人判题/考试/自动收卷（worker还没实现）、Firefox/Safari/其他操作系统、production新实验/mastery部署、Playwright生产浏览器。

## V0.5 Notebook AST worker / Daily Progress（隔离dev，不部署）
- PASS：`tests.unit.test_notebook_grader` 5项，在Portal依赖镜像内运行：cell.id/marker定位、插入Markdown不按序错位、歧义转人工、outputs-only codehash去重、真实测试表驱动codeHash变化后重评、immutability mode0440、路径symlink拒绝、worker running任务陈旧恢复。
- PASS：Day01私有rubric在`.gitignore`下，public metadata不含expected sources。扫描只对registry 4个文件（Day01 03/05/06/07）且个人host目录只读；job快照保存440，私有rubric仅只读挂grader worker。
- PASS：隔离worker自动扫描和POST force-scan；临时Notebook改成全对代码后AST job评分9/9、题项9/9；Portal页面反馈不含预期表达式。对四份评分覆盖总计25题/30分，讲解Notebook不评分。
- PASS：通过Hub SSO启动v05day01的单用户Notebook；Contents API PUT持久修改同一个Day01 Notebook代码单元、保存后点击立即评卷，worker按code hash重读，错误变体显示8/9，改回后9/9；证明用的是DockerSpawner个人home bind mount。未执行notebook代码。
- PASS：teacher `/teacher/daily-progress/`日看板、单学生详情、单Notebook评卷详情/teacher-only快照文件下载；student读取本人结果，访问教师日报/快照403；CSV由dev路由生成。北京时间时间边界通过HTTP样本。
- PASS：`tests.unit.test_grading`普通练习AST blank比较4项；仅parse表达式、不运行学生代码。
- NOT RUN：PyCharm实际客户端/worker同步；其他Day02–Day19尚无rubric；真实科学库执行测试、隐藏测试执行/异常/超时/内存防护；worker持续5分钟自动周期空载验证、full worker挂起后实际重启恢复；代码执行判题本身不存在。

## V0.5 Notebook评卷worker/每日看板（dev only）
- PASS：`tests.unit.test_notebook_grader` 5项在Portal依赖镜像中运行；cell.id/marker fallback、单元格插入后不按序错位、歧义人工审核、code hash忽略outputs、保存内容改变新job、去重、不可变0440快照、symlink拒绝和15分钟stale task恢复。
- PASS：Day01私有rubric注册4份Notebook/25题/30分；通过`check-contents`之外的隔离服务：临时个人work path放全对03代码填空Notebook，学生点击立即评卷后独立AST worker返回9/9。
- PASS：同隔离Full Compose JupyterHub通过Contents API读取此用户持久Notebook；Contents API PUT改答案、保存后评分从9/9变8/9；再恢复源码，评分回9/9。worker没有执行Notebook。
- PASS：学生Notebook成绩/题目feedback HTTP、教师每日进度/单学生详情、Teacher-only snapshot下载与student403；CSV/北京时区代码路径。
- PASS：`docker compose config --quiet`；gradeworker独立Docker service，无Docker socket；students目录只读，teacher rubric目录仅worker RO挂载，grading snapshots分离卷。
- 环境：`.venv`未存在且没有安装宿主Python依赖。Host `unittest discover`结果111项，其中106 PASS、5项SQLAlchemy worker相关SKIP；worker的5项SQL/DB集成unit在隔离Portal image中PASS。总不能把skip冒充PASS。
- NOT RUN：生产部署/DB migration；Day02–Day19 rubric覆盖；独立执行型考试判题/隐藏测试/强制timeout或memory kill；Worker持续5分钟扫描节奏实时时钟、真机PyCharm保存；worker崩溃后真实部署级重启演练；四人同时评卷和考试收卷。

## V0.5 Notebook评卷四用户隔离并发（隔离Full Compose）
- PASS（部分链路）：4个临时学生并行Portal登录→Hub启动→各自Notebook Contents API读取/PUT保存→点击立即评卷→Day01 AST 9/9。可用时间4.68–7.98秒。
- PASS：四个学生具有单独work bind mounts和user_id任务；测试学生各有不同目录文件内容，跨账号API403；4个私有保存/评卷snapshots落独立user_id路径；Hub API停止四容器后`docker ps`无该四个Notebook。
- PASS：临时教师/学生HTTP页面显示今日mtime保存、评分、Notebook题目反馈和Snapshot下载；student download snapshot403，teacher authenticated download nbformat4 snapshot200。
- 资源快照：Notebook每个124.6MiB，grader约44MiB/512MiB，Portal约72MiB，Hub约152MiB，Postgres约42MiB。测试期间外部`Strata`重新占GPU约11786MiB，host MemAvailable降至约4.3GiB；Notebook为CPU模式，未停止/操作Strata。此为测试时单次快照，非峰值/容量SLA。
- NOT RUN：执行型判题、隐藏测试、4人Jupyter Notebook大规模模型运行、考试/收卷并发、worker双实例抢锁/长时间queue perf。当前grader串行AST-only，生产没有worker。

## 专项练习格式容错文本判分（用户澄清）
- PASS：`tests.unit.test_grading`验证空白/标点可忽略、内容词元顺序和正负数字仍区分；blank代码题AST兼容布局差异并拒绝不同操作符。
- PASS：单测验证题库 canonical blank答案均可匹配；文本匹配器仅做Unicode/正则token处理，不执行学生输入。Notebook AST评分worker独立。
- Portal `main.grade`已改用容错文本匹配；随后作为最小镜像补丁部署生产，生产grade smoke PASS（见紧随其后的部署记录）。

## 2026-11-29专项练习判分生产增量部署
- PASS：部署前PostgreSQL pg_dump custom archive 117936 bytes，0600，SHA256 `eb2a23501cf821f487044104168c0b01f9697b243258300541181bc94c1ef9bb`；`pg_restore --list` 78 TOC entries；未做恢复演练。无DB migration。
- PASS：以既有生产Portal镜像为base构建最小增量镜像`sha256:b8a5b5b34c05413ea14bf825b7028a161c87ea557fdb7f298484b3d05e94a205`；回滚tag`ai-contest-portal:rollback-practice-20261129T162507Z`保存旧镜像`sha256:d3f452c48d5bc813cb18714d44d6118d35ca41ae6dbdfee292423b86e4891680`。
- PASS：只重建Portal；Hub/nginx/Postgres未重启，`nb-stu03`运行中。生产Portal healthy；localhost与公网healthz 200，登录页200，匿名材料/练习受权限保护并303跳转；原生产材料/PDF/Notebook/8个实验read-only smoke PASS。
- PASS：在更新后的Portal容器直接运行纯内存grade样例：输出题容忍空格/标点差异而不放宽内容/顺序/数值；blank代码仅允许AST格式等价并拒绝操作符变化。
- 声明：这次不代表V0.5完整发布。40实验扩展、Mastery、Notebook grading worker/日报、执行型判题与考试仍未部署。

## Notebook覆盖盘点工具
- PASS：Day00发布前`python3 tools/notebook_grading/coverage_inventory.py`显示132条、4条AST注册、128未注册；当前Day00发布后135条、4条AST注册、131未注册、0缺失、0登记哈希不符；执行型评分0条。
- PASS：`python3 -m unittest tests.unit.test_notebook_coverage_inventory -v` 3项（覆盖模板哈希变化、未登记、路径/多余注册及symlink边界拒绝）。未运行学生代码。
- PASS：当前host完整`unittest discover` 121项，116 PASS、5因宿主缺SQLAlchemy而SKIP；5项worker SQL tests在Portal依赖镜像单独通过。

## V0.6首轮：课程结构审计与Day00预览发布
- PASS：`python3 tools/courses/audit_curriculum.py`解析22 published releases/132 Notebook entries（19 daily+3 sample），缺失0；125个manifest词条、147引用；评分登记4、execution verified 0。JSON逐本证据为`reports/v06/curriculum_audit_inventory.json`。
- PASS：`tests.unit.test_curriculum_audit` 3项覆盖角色/内容计量、重复/穿越路径和符号链接拒绝；`tests.unit.test_day00_v06` 2项覆盖三阶段、空白独立编程cell、published=false、ID保持/重建确定性及staged manifest checksum。
- PASS：Day00 A/B/C各在`ai-contest-notebook:stable`、network none、1CPU/1GiB运行干净Notebook：15/17/17 cells，均0 error output；代码只在容器临时工作目录运行，staging只读挂载。
- PASS：`tools/courses/day*.py` 20个生成器使用`compile()`做语法解析；没有执行生成器或改写旧课程。
- PASS：最新host完整unit 121项，116 PASS、5因host缺SQLAlchemy而SKIP；Playwright/4人V0.6/PyCharm本轮NOT RUN。没有执行学生任意代码或执行型评卷。
- Day00随后按用户明确要求以UNVERIFIED无评分预览发布；最初staging仅作为草稿，生产详细变更见下文。

## 2026-11-30 Day00 V2早期试运行发布（随后由V3替代并撤回）
- Authorization: 用户明确要求部署。该记录是早期V2 preview，随后因保护生成CSV不覆盖行为而撤回，当前状态请看下方V3记录。范围仅Day00，无自动评分；不是完整V0.6发布。
- Backup: `data/backups/curriculum_manifest_pre_day00_v06_20261130T083641Z.json`，mode0600，SHA256 `5907d13fa209ceda6ff2f4a4944fbab54e6db9732c71c5382f5af30396d8823f`。不改数据库，无schema迁移，无DB restore必要。
- PASS：发布器质量状态明确为`UNVERIFIED`，`tools/publish_course.py --check`通过23个release；当前生产manifest 135 Notebook（Day00新增3）。Day00无grader注册，不计成绩/Mastery。
- PASS：生产Portal管理员只读课程列表/详情显示Day00试运行预览且原课程仍在；本机/公网healthz 200，Portal仍使用原image `sha256:b8a5b5b34c05413ea14bf825b7028a161c87ea557fdb7f298484b3d05e94a205`。
- PASS：在独立临时目录用实际Hub Seeder测试5个文件只seed一次，第二次运行不覆盖人为修改。未登录真实学生账户、未批量写入任何学生Home；已有学生下次登录时走已有add-only流程。
- 修复：发布器临时文件复用曾把`curriculum/manifest.json`留为0600，Portal UID无法读取；部署后将公开课程manifest恢复为0644，并在`shared/course_manifest.save()`添加权限回归。生产Portal立即能从bind mount读到Day00，无需重启。
- 没有重建Portal/Hub/nginx/Postgres，也没有停止任何Notebook。Day00 3本在隔离镜像单本执行0 error；本次发布质量门仍标UNVERIFIED，因为没有逐点教师审核、隐藏评测或完整发布gate。
- NOT RUN：真实学生登录后的seed、Playwright浏览器、四学生并发/PyCharm、自动评分/成绩迁移。本报告不代表V0.6全量验收。
- 回滚方式：`python3 tools/publish_course.py day00-python-foundations-v2 --retract`（撤回清单，保留release/学生副本）；manifest备份恢复办法见`docs/V06部署与回滚.md`。

## 2026-11-30 Day00 V3试运行生产状态（V2已撤回）
- PASS：V2早期预览因`Path.write_text`会重写同名示例CSV而撤回为`published=false`，保留release文件/可能存在的学生副本，不覆盖或删除。V3改用随release下发的只读CSV输入和`open('x')`独占输出。当前活动release为`day00-python-foundations-v3`，destination `模块零Python基础/Day00_V3`。
- PASS：V3含3本Notebook、路线/总结及合成只读CSV数据共6个文件；使用`Path.open('x')`创建独立输出，文件已存在时不覆盖。质量状态`UNVERIFIED`，没有评分/成绩/Mastery。
- PASS：V3发布前manifest备份`data/backups/curriculum_manifest_pre_day00_v3_20261130T090603Z.json`，0600，SHA256 `c5bc18e9194f75b68e5b4e37aee7b5daedbd4b33f4f48ac2efec3f608d5eb1ad`；Day00前备份`data/backups/curriculum_manifest_pre_day00_v06_20261130T083641Z.json`（0600，SHA256 `5907d13fa209ceda6ff2f4a4944fbab54e6db9732c71c5382f5af30396d8823f`）。无数据库迁移。
- PASS：V3 A/B/C在隔离Notebook镜像均0 errors；C阶段在相同临时工作目录用干净内核连续运行两次，`open('x')`输出CSV的SHA未变化。
- PASS：当前manifest共24条（23 published），published entries为135份Notebook；V2为false、V3 true、二者校验和都匹配。`tools/publish_course.py --check` PASS。
- PASS：生产管理员只读课程目录/Day00 V3详情可见新preview和旧课；Portal未换image，local/public healthz200。Seeder临时目录测试V3 6文件只seed一次且不覆盖已有修改；未批量操作真实用户Home。
- PASS：发现publisher可重用0600临时文件导致manifest不可读后，修复生产manifest为0644，并给`course_manifest.save()`增加0644回归；Portal非root账号实际读manifest成功。
- NOT RUN：真实学生触发Seeder/是否存在旧V2副本、Playwright、4人并发/PyCharm/自动评分。Hub/nginx/Postgres/Portal均未重启；不代表V0.6完整发布。
- 回滚当前V3：`python3 tools/publish_course.py day00-python-foundations-v3 --retract`。回到V3部署前可恢复备份`curriculum_manifest_pre_day00_v3_20261130T090603Z.json`；完全回退到Day00前用`curriculum_manifest_pre_day00_v06_20261130T083641Z.json`。撤回不删除root releases或学生目录副本，禁止递归删除用户数据。

## 登录后进入实验环境404修复（2026-11-30）
- FAIL根因确认：Nginx访问日志记录`/student/connect` referrer下浏览器请求`/hub/user/<user>/lab/tree/`并404；该`/hub/`前缀只用于JupyterHub控制面，单用户server路由是`/user/<user>/...`。
- PASS：Portal中student connect、student home、course detail及Notebook-progress URL生成改为`/user/`；`tests.unit.test_notebook_urls`验证标准路径与编码；IDE auth unit 20项PASS。
- PASS：生产采用基于当前V3 preview Portal image的最小overlay，仅改旧production `main.py`链接；Portal healthy，本机/公网healthz 200，course/student-connect read-only smoke验证link为`/user/admin/lab/tree/`且不含`/hub/user/`。
- PASS：更新后Nginx观测到Jupyter `/user/<user>/api/contents`等200及WebSocket101；近期未出现`/hub/user/`错误路由。
- NOT RUN：未代表学生启动新Notebook或让报告问题学生重新登录验证，避免消耗/操作其真实工作目录；用户刷新后应可重试。没有DB migration；Hub/nginx/Postgres未重建。
- 热修镜像Image ID `sha256:57a89948e83eba53c7e9efc8824fb3d10b121091a56e9bcfb512bd8d4a28182e`；旧Portal rollback tag `ai-contest-portal:rollback-user-url-20261130T095352Z`。
- 最新host完整unit 121项，116 PASS、5因host缺SQLAlchemy而SKIP；Playwright截图NOT RUN。

## 2026-11-30 登录后进入实验环境404热修
- PASS：根据Nginx access log定位错链：Portal生成`/hub/user/<user>/lab/tree/`返回404；Hub browser user-server应为`/user/<user>/lab/tree/`，`/hub/`仅用于控制面。
- PASS：Portal当前镜像基于生产版做最小URL前缀修复；根代码同时统一student home/connect/course-detail/Notebook进度链接。`tests.unit.test_notebook_urls`测试username/path URL编码；IDE auth单测20 PASS。
- PASS：生产管理员read-only `/student/connect` link与`/courses/`页面smoke；真实生产Nginx后续观测`/user/.../api/contents`返回200及WebSocket101，未再看到近期`/hub/user`。
- PASS：Portal healthy，本地/公网healthz 200；Hub/nginx/Postgres未重启；无DB迁移。
- NOT RUN：没有以报告问题的学生身份重新进入或启动其Notebook（避免操作真实学生目录）；Playwright截图/完整V0.4集成套件未重跑。请学生刷新后再试；若仍报错请提供浏览器地址栏路径和时间。
- image `sha256:57a89948e83eba53c7e9efc8824fb3d10b121091a56e9bcfb512bd8d4a28182e`; rollback tag `ai-contest-portal:rollback-user-url-20261130T095352Z`。
- 最新host完整unit 121项（116 PASS、5因缺宿主SQLAlchemy而SKIP）。

## 模块一题目表述修订试点
- PASS：模块一published manifest 63份Notebook逐本结构解析；`tests.unit.test_module1_clarity`两项通过，覆盖staging不覆盖、代码行不变和边界文字。
- PASS：离线Notebook镜像Pandas实际验证金额199/200/201分类为小额/大额/大额。
- PASS：host完整unit 130项，125 PASS、5 SKIP（宿主缺SQLAlchemy）。
- NOT RUN：全部模块一逐题人工审校/参考答案执行/真实学生试读与正式发布。生产目录及学生现有文件未修改。
- PASS：Day05 staging讲解Notebook在离线Notebook镜像（1CPU、1GiB）执行18 cell、0 error outputs；扩展测试对5份练习Notebook验证原可执行代码行不变。完整63本教学审校、练习参考答案运行和生产部署 NOT RUN。
- PASS：Day01 staging讲解Notebook在无网络、1CPU/1GiB镜像干净内核执行27 cell、0 error output；3项模块一单测PASS。未执行Day01练习参考答案或对其他Notebook逐题完成审校。
- PASS：`tests.unit.test_module1_prompt_patches_v06` 2项验证Day02–Day04、Day06–Day08 V2提示副本的可执行代码token不变；6个讲解Notebook离线执行0 error outputs；内容仅在staging、未发布。
- PASS：当前host完整unit 130项，125 PASS、5 SKIP（宿主缺SQLAlchemy）。

## 模块一63本题干审计续做（开发staging，生产未动）
- PASS：`tools/courses/audit_module1_questions_v06.py`针对63本输出331处code blank的题干/cell ID清单；当前115处启发式flags，其中76处同代码行未识别提示文本（包括官方样题PDF另有题意的16处，不能直接认定为缺陷）。Day09旧`03/04/05/07/08`独立明确有59处裸编号提示。
- PASS：Day09 V2 10个标准编号Notebook仅在`staging/v06/module1-v2`，manifest `published=false`；修复X标签泄漏和Scaler数据泄漏，补全题干，新增无骨架独立任务。原Day09 root release未改。
- PASS：Day09 V2前置/讲解/阅读/独立4本干净内核0 errors；用不入库参考填法填满限时测试19个空位后运行，所有断言通过、0 error output。
- PASS：Day02–04/Day06–08的6个staging V2版本prompt patch保持可执行Python token不变；六份讲解及Day01–Day09整合包的九份知识点讲解Notebook均在离线镜像执行0 errors（Day09详细讲解32 cells）。
- PASS：`staging/v06/module1-autonomy-v2/`包含Day01–Day09九个V2 release和无代码骨架独立任务；9份空白独立Notebook离线执行0 errors。仅验证空白Notebook能运行，不等于题目解法正确、质量门通过或人工评分。
- PASS：`tests.unit.test_module1_independent_v06` 2项验证九release均published=false、空白代码区、校验和和staging来源未变。
- PASS：最新host完整unit 132项，127 PASS、5因宿主缺SQLAlchemy而SKIP。逐题教研审核、全部独立题参考解/错误变式、教师rubric、学生试读NOT RUN；V2未发布生产。

## V0.6官方样题专项对齐首轮（staging only）
- PASS：学生组/职工组官方PDF原件页数11/8，SHA-256登记到`reports/v06/official_sample_alignment_coverage.json`；学生组Module1识别出13步53个编号空位。全量题目/单元格映射仍PARTIAL。
- PASS：Day19依据学生组PDF第8页步骤13–14修订V2 generator：`predict_image(image_path, model)`两个参数、只返回Python整数索引；调用处映射类名；logit不叫confidence。讲解和教师答案8本在隔离镜像0 errors；三个单测PASS。原release/学生文件未改。
- PASS：Matplotlib/Seaborn/OpenCV各产生合法PNG `image/png` MIME；一次性本地JupyterLab 4.6.6 + Playwright实际运行3格，3个图片节点均完整且尺寸非零，截图`reports/v06/screenshots/official-mime-jupyterlab.png`。容器已停止。
- PASS：发布学生Notebook backend审计发现65处Agg，建立11个未发布V2 overlay覆盖全部65处；`nbkit`生成层将Agg模板转为交互inline，`MPLBACKEND=Agg AI_CONTEST_HEADLESS_TEST=1`保留headless测试backend。9个Matplotlib/Seaborn/OpenCV/PyTorch课程generator输出检查PASS；Day06/07/13 inline MIME及Day06/07/13/15 Agg模式Notebook执行0 errors。
- PASS：Day09 staging新增“官方13步原顺序复刻”（明确演示scaler先fit全量会泄漏）与“无泄漏工程流程”两个模式；二者隔离执行0 errors。原正确工程实践V2仍保留。
- PASS：Day05学生组PDF第3页步骤5.1–5.3生成40道A/B/C分层无代码骨架训练提示；Day06/07按官方PDF增加18道A类图表参数空白练习。两套均仅staging，答案键、网页ID和自动评分NOT RUN。
- NOT RUN：Day06/07题目接入portal、全部53点与职工组完整注册、等价/错误答案、四学生并发、生产Hub图表显示。生产`curriculum/`未改，无部署。
- 最新host unit 149项，144 PASS、5因host缺SQLAlchemy而SKIP；新增官方对齐与首页版本测试均PASS；`git diff --check`PASS。

## V0.7首页标题生产发布
- PASS：模板Jinja语法/版本断言通过；host完整unit 149项，144 PASS、5 SKIP。
- PASS：只重建Portal镜像`ai-contest-portal:v0.7`，按Compose现有`IMAGE_TAG=dev`约定retag部署；Portal healthy，本机healthz及公网首页HTTP成功，返回HTML包含`AI Contest Lab v0.7`。
- PASS：仅Portal容器重建；Hub、Nginx、Postgres和运行中的Notebook容器均未重启；无DB迁移、课程manifest/学生文件未改。回滚tag和命令见`reports/v07/homepage_version_deploy.md`。

## v0.7.1官方考点评级与课程增量发布
- PASS：完整host unit 149项，144 PASS、5因宿主缺SQLAlchemy而SKIP；官方tier matrix测试覆盖220本manifest Notebook、285题库题，并确认学生组53个官方Module1空位与原样题Notebook cell/source line一对一。
- PASS：临时Portal + 临时PostgreSQL HTTP smoke验证学生必考默认筛选、五类评级、student/worker组隔离、未掌握/错题筛选、53个官方编号cell直达，以及课程详情Notebook/逐cell等级；测试库与账号为一次性容器。
- PASS：官方评级侧车不含答案/代码，285个qid都可载入；worker专属列表为空时显式提示不计入学生组。
- PASS：`tools/publish_course.py --check`确认38个published release、220份Notebook和全部校验和；v0.7.1新增15个release为新ID/新destination，均quality gate `UNVERIFIED`，旧release/学生Home不覆盖。
- 生产Portal v0.7.1健康、公网首页标识v0.7.1；仅Portal restart刷新侧车/manifest。reference-answer equivalence、grader、职工组单独题库和四学生并发NOT RUN。

## V0.7.2专项练习课程顺序
- PASS：bank题目排序键按Module1 Day01–09 → Module3 Day10–13 → Module2 Day14–19，同日保持`bank.json`原始顺序；`/practice/next`复用同一训练序列。默认筛选已改为学生组“必要基础”，可切必考/高频/变式/扩展及未掌握/错题。
- PASS：临时Portal+PostgreSQL HTTP integration验证默认第一题np-01、分页顺序、下一题一致、分组/评级筛选和官方Notebook跳转。
- PASS：最新host unit 149项，144 PASS、5因宿主缺SQLAlchemy而SKIP；`tools/publish_course --check` 38 releases/220 Notebook。
- PASS：生产Portal image `sha256:1135a4e9e564267e4e05787dcf736294853e4e01390cf1b5c6e3d50341a7a8bb` healthy；公网首页v0.7.2、healthz HTTP 200。仅Portal服务重建，无数据库迁移、Hub/Nginx/Postgres/学生Notebook重启。

## Day06图表显示入口修复（开发中）
- PASS：已发布V2 inline讲解Notebook离线执行产生6个有效`image/png`，0 error outputs。
- PASS：主页课程选择单测3项；host完整unit 152项，147 PASS、5因宿主缺SQLAlchemy SKIP；manifest 38 releases checksum PASS。
- NOT RUN：生产部署、本次报告学生账号实际验证；旧学生文件未修改。

## 职工组选手账号与课程 v0.7.3
- PASS：host unit 159项，154 PASS、5因宿主缺SQLAlchemy而SKIP；worker角色/course access、Seeder分组隔离及Matplotlib inline回归。
- PASS：候选Portal+临时PostgreSQL HTTP smoke创建职工组选手账号；课程按角色隔离，跨组课程和题目访问404。
- PASS：职工组模块一/二/三完整讲解Notebook隔离镜像执行10/9/12 cells，0 error outputs；模块三PNG MIME 6张。临时副本填齐8个PDF空位后输出虚构卡号`1234 5678 9012 3456`。
- PASS：模块一inline V2执行0 errors并输出1个有效`image/png` MIME；显式inline设置位于pyplot导入之前，调用`plt.show()`。
- PASS：职工组课程页指向新release，旧V1课程链接404、新V2详情200；当前worker账号Seeder add-only收到V2/M2/M3 release。
- PASS：`tools/publish_course.py --check` 41 published releases。
- PASS：生产Portal v0.7.3/Hub healthy，公网首页v0.7.3、`healthz` 200。当前启用worker账号已被role-scoped Seeder add-only补发3门worker课程；无覆盖/删除。nb-stu01/02/03容器ID保持一致。
- NOT RUN：真实worker账号的浏览器图片节点、四人并发。教师逐空审核/grader仍未完成；worker releases质量门保持UNVERIFIED。

## V0.7.4 Module1 V2 inline替代显示
- PASS：学生组旧sample M1、Day06–09及原official visualization V2从当前课程目录撤下，匹配V2 inline保持published；原release文件和已有个人副本保留。职工组V1亦保留但V2 inline为当前链接。
- PASS：新增`module1-official-visualization-v2-inline`清洁内核40 cells/0 errors，PNG image MIME输出；候选Portal/Postgres验证V2链接和53个官方点指向inline样题。
- PASS：Unit 160项，155 PASS、5因host缺SQLAlchemy SKIP；manifest check 36 published。
- PASS：Portal v0.7.4 healthy、公网版本/healthz；7个活跃学生账号add-only补发6个inline releases，27新文件交付、15项up-to-date；没有覆盖/删除文件。仅Portal重建，Hub和运行中Notebook未重启。
- NOT RUN：真实学生浏览器逐账号图像显示与四人并发；quality gates保持UNVERIFIED。

## V0.7.5 Jupyter Notebook 404修复
- PASS：Notebook URL helper现在构造`/hub/spawn?next=<user-server-file>`，保留中文文件路径及官方cell fragment；单测覆盖root/file/template与fragment。
- PASS：候选Portal+临时PostgreSQL HTTP验证student和worker课程详情均返回spawn URL，`next`准确指向对应组的实际课程目的路径。
- PASS：宿主unit 161项，156 PASS、5因host缺SQLAlchemy SKIP；manifest 36 published releases。
- PASS：生产Portal v0.7.5 healthy、公网首页和healthz 200；仅Portal重建，无Hub/DB/Nginx/Notebook重启。worker V2文件已存在且UID1000可读。
- NOT RUN：用真实worker浏览器确认Hub spawn成功并打开Notebook；检查时无该worker对应的运行server。

## V0.7.6 Module1 `plt.show()`断言顺序
- PASS：Day06/Day09 current V3 inline release修正，所有当前published Module1 notebooks静态扫描无`assert`位于`plt.show()`之后。
- PASS：Day06 V3 full course quality gates全通过；Day09 V3无泄漏讲解0 errors/10 PNG，临时填齐限时题0 errors。
- PASS：host unit 162项，157 PASS、5 SKIP；manifest 36 published；7活跃学生账号2个V3 course release Seeder状态共14项up-to-date，不覆盖旧文件。
- NOT RUN：真实学生浏览器图像节点检查；已运行Notebook容器未重启。报告`reports/v076/plt_show_assert_order.md`。

## stu03 JupyterLab空白页 / v0.7.6 Notebook线程限额
- PASS：日志根因确认`RuntimeError: can't start new thread`导致`/api/contents` 500，容器pids.current=513、原pids_limit=512；临时调到768后不重启容器，API status/contents均200，`/lab`返回HTML。
- PASS：Hub新spawn环境注入OPENBLAS/OMP/MKL/NUMEXPR/BLIS/NUMBA线程上限1；unit 163项，158 PASS、5 SQLAlchemy缺失SKIP。
- PASS：Portal/Hub v0.7.6 healthy，stu03容器ID保持不变；未停止server、未改学生文件。
- NOT RUN：真实浏览器UI及stu03保存后重启到单线程配置的端到端验收。当前stu03容器仍为临时768 PIDs限制，重启后Hub配置回到512并启用线程池限额。

## V0.7.7 Portal logout初版（被v0.7.8替代）
- PASS：helper单测和fake Hub request shape验证。
- LIMIT：JupyterHub登录cookie可能限定在`/hub/`路径，Portal `/logout`不一定收到；该版本方案不保证停server，后由v0.7.8内部stop-self路由替代。

## V0.7.8 退出时停止当前账号Notebook
- PASS：Portal+临时PostgreSQL+fake Hub smoke验证logout调用`/hub/internal/portal-stop-server`，只发送当前Portal session账号和共享内部token；不传目标账号表单、不使用admin API token。
- PASS：Hub v0.7.8配置/handler可导入；生产stop-self路由无token403，携有效internal token对不存在的探针用户返回204，未停止任何实际server。
- PASS：unit 166项，161 PASS、5 host SQLAlchemy相关SKIP；Portal/Hub healthy、公网版本/healthz PASS。仅Portal+Hub服务更新，无DB迁移，现有nb容器未主动停止。
- NOT RUN：对真实Hub用户执行logout并确认server停止、账号切换端到端；未对stu03或其他现有Notebook调用stop。

## V0.7.9 职工组ZIP训练包导入
- PASS：任务1/2/3 Notebook适配JupyterHub相对路径、运行输出清理、inline图表；隔离Notebook镜像分别19/24/20 cells、0 error outputs，PNG MIME 1/1/9张。
- PASS：Portal worker course list集成smoke；当前worker账号Seeder对3个新bundle均up-to-date，旧工作文件未覆盖/删除。
- PASS：`tools/publish_course.py --check` 36 published；host unit 168项，163 PASS、5 host缺SQLAlchemy SKIP。
- NOT RUN：实际worker浏览器逐本运行、grader/参考答案等价性审定及并发。答案速查未随学生课程发布。

## 教师发布练习包
- PASS：170 单测（165 通过、5 跳过）；隔离 Nginx 320 MiB ZIP 上传、分组和 add-only 下发；实际 ZIP 本机生产入口 HTTP 201，7 份各 79 文件。
- FAIL：首次公网尝试实际 ZIP 超时且未发布；公网大文件及浏览器端验收 NOT RUN。详见 `reports/practice_package_publication.md`。

- PASS：练习包按名称下发/删除隔离 HTTP 验证；旧副本保留，学生与无 CSRF 删除 403。单测 174 项（169 PASS、5 SKIP），生产健康检查通过。当前学生组包按名称创建工作目录。

- PASS：账号切换隔离集成模拟同一浏览器残留旧 Hub Cookie，实际 Hub 已切到新账号，工作目录目标正确，旧目录请求 403；174 单测（169 PASS、5 SKIP）、生产本机/公网健康检查 PASS。stu03 浏览器实际重试 NOT RUN。
