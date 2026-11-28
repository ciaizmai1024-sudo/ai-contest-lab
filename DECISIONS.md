# 决策记录
- D1 全 Docker 部署 (Compose + JupyterHub + DockerSpawner), 不开发原生/混合部署。本机 `.venv` 仅用于开发期校验样题 Notebook 与题库, 非部署形态。
- D2 Portal: FastAPI + SQLAlchemy 2 + Alembic + Jinja2 + HTMX, 静态资源本地化。
- D3 SSO: Portal 作为 OAuth2 Provider? 待评估: 首选 JupyterHub 自定义 Authenticator 通过 Portal 的 OAuth2 授权码流程。版本兼容性须在 Docker 可用后验证 (BLOCKED)。
- D4 task2 保存/加载文件名不一致: 保存 test_weather.pth 并同步复制 weather.pth。
- D5 天气 CNN 采用 200×200 输入, padding=2, 以满足 24×50×50 (见 docs/sample_analysis_student.md)。
- D6 职工组 NLP 向量化采用 TF-IDF (训练集 fit)。
