# 从自己电脑的 IDE 连接实训平台

平台使用 JupyterHub 自带的 **API Token** 认证外部编辑器：不新建账号、不新建密码，用的还是
平台账号（登录名和密码不变）。学生端页面在 Portal 左侧「电脑连接（IDE）」
（地址 `/student/connect`），会显示你自己的服务器地址，可直接复制。

## 1. 前置条件

- 账号已激活，并且**已经改过初始密码**（没改密前 Portal 会拦住所有 Notebook 访问）。
- Notebook 服务器已经启动过一次（浏览器打开「实验环境」→ JupyterLab 加载完成）。
  Token 也能启动/停止自己的容器，但第一次建议用浏览器，便于看到启动失败原因。
- 校园网内用 `http://172.22.22.131/…`；从公网访问必须用 `https://858144.xyz/…`，
  不要把 Token 发往 http 地址。

## 2. 生成一个只够用的 Token

1. 浏览器进入 JupyterLab → 菜单「Help → Settings → Token」或访问 `/hub/token`（地址栏把
   `lab` 改成 `token`）。
2. `Token note` 填 `pycharm` 或 `vscode`（便于事后认出是哪个设备），有效期建议 `1 Day`。
3. `Permissions / scopes` 只填一行：

   ```text
   access:servers!user=你的登录名
   ```

   如果编辑器还需要查看服务器状态，再追加 `read:servers!user=你的登录名`。
   不要勾选/填写 `admin`、`tokens` 或全局权限。
4. 点 Generate Token，**立刻复制**。页面关掉后无法再查看，只能重新生成。

## 3. 在编辑器里填什么

服务器地址形如 `http://172.22.22.131/user/你的登录名/`（**末尾的 `/` 要保留**，
不要填 `/hub/` 开头的地址）。

### VS Code

1. 安装 Microsoft 的 **Jupyter** 扩展（内含 Python 扩展）。
2. `F1` → `Jupyter: Specify Jupyter Server for Connections` → 选 `Existing` →
   粘贴上面的地址（`http://` 或 `https://` 按实际入口）。
3. 提示 `Enter the password or token`（或 `Jupyter Server URI` 要求凭据）时粘贴 Token：
   VS Code 会把 Token 放进请求头，不会拼到 URL 上。
4. 新建/打开 `.ipynb` → 右上角 `Select Kernel` → `Existing using URI` →
   选择平台上的服务器 → `Python 3 (ipykernel)`。

### PyCharm Professional（只有专业版支持远程 Jupyter）

1. `Settings / Preferences → Tools → Jupyter`。
2. `Configure server`（或 `+ Existing server`），`Server URL` 填
   `http://172.22.22.131/user/你的登录名/`，末尾 `/` 保留。
3. 点 `Test`：弹窗要求凭据时粘贴本人 Token。
   **不要**填成 `...?token=xxx` 这种地址——本平台拒绝 URL 里的 Token。
4. `OK` 后新建笔记本，右上角选择该服务器。

### 命令行 / 自检

```bash
curl -sS -H "Authorization: token <你的Token>" \
  http://172.22.22.131/user/你的登录名/api/status
```

返回带 `{"started": ...}` 的 JSON 就说明链路通了。

## 4. 连不上时看什么

响应体是 JSON，里面 `reason` 字段就是被拦下的原因（网关日志里也有同一个值，教师可查）：

| 现象 / reason | 含义 | 处理 |
|---|---|---|
| `401`（无 reason 或 `TOKEN_INVALID`） | Token 无效、过期、已撤销，或粘贴时被截断 | 到 `/hub/token` 重新生成，整段重新粘贴 |
| `401 URL_TOKEN_DENIED` | 把 Token 写在了地址里（`?token=`） | 只填服务器地址，让编辑器把 Token 放请求头 |
| `403 CROSS_USER` | 地址里的用户名不是本人 | 地址必须是 `/user/你的登录名/` |
| `403 SCOPE_DENIED` / `METHOD_DENIED` | 访问了别人的账号，或想用 Token 生成新 Token | 用本人地址；按最小权限生成 Token（启动自己的容器是允许的） |
| `403 ACCOUNT_DISABLED` | 账号被教师禁用 | 联系教师开启 |
| `403 PASSWORD_GATE` | 还没改初始密码 | 先在 Portal 改密码 |
| `403 ADMIN_TOKEN` | 用了管理员 Token | 用本人账号重新生成 |
| `403 IDE_DISABLED` | 教师关闭了外部 IDE（通常是模拟考试期间） | 用浏览器作答，或等考试结束 |
| `503 HUB_UNAVAILABLE` | Hub 暂时不可达 | 稍后重试；持续出现报时间给教师 |
| `502/503` + 中文重试页 | Notebook 正在启动或已被回收 | 回浏览器点一次「实验环境」，等启动完成再连 |

## 5. 安全要求（学生会考、教师都要记住）

- Token 等同密码：只显示一次；不要截图、不要写进笔记本、不要提交到 Git、不要发到群里。
- 只用自己的 Token；管理员 Token 连不上 IDE。
- Token 只能作用于你自己的环境：可以启动/停止自己的容器（等同 JupyterLab 的
  "Stop My Server"），**不能**用它生成新的 Token，也不能读别人的账号。
- 随时可在 `/hub/token` 撤销；撤销后新连接最迟 5 秒内被拒绝（网关有 5 秒缓存）。
  账号被禁用后，旧 Token 同样立即不可用。
- 正式模拟考试期间教师会把 `IDE_ENABLED` 设为 `0`，此时 Token 全部拒绝，
  浏览器里的 JupyterLab 不受影响；考试作答与收卷只以 JupyterLab 中保存的笔记本为准。

## 6. 教师侧（部署与检查）

- 开关：`IDE_ENABLED`（默认 `1`）。关掉再恢复：

  ```bash
  IDE_ENABLED=0 docker compose up -d portal      # 关闭外部 IDE（模拟考试期间）
  docker compose up -d portal                    # 恢复默认（=1）
  ```

  只影响 Token 通道，浏览器通道不变。
- 看日志：网关访问日志（`docker logs ai-contest-lab-nginx-1`）每行带
  `user=<账号> deny=<原因>`，并且带 `token=` 的查询串被替换为 `token=[hidden]`，
  不会把 Token 明文写进日志。
- 审计：Portal 会把 Token 拒绝记成 `ide_denied` 审计（同一账号同一原因每分钟一条）。
- 没有为 IDE 新增任何账号表、Token 表或后台服务；Token 的生成与撤销仍然只在 `/hub/token`，
  Portal 不看也不存 Token 内容，只负责「账号是否可用、是否本人、是否允许 IDE」这三层规则。

## 7. 目前未验证的部分

真实 VS Code / PyCharm 客户端尚未在本机实测（宿主未安装这两个客户端），
自动化测试覆盖的是与它们请求方式一致的 REST/WebSocket 链路。
学生第一次连接时请按上面步骤操作，若卡住把 `reason` 值和截图（不含 Token）发给教师。
