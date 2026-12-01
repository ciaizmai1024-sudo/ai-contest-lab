# V0.7首页版本号发布记录

## 范围

按授权只调整Portal公共标题：浏览器`<title>`增加`v0.7`，顶部平台品牌和学生工作台标题显示`v0.7`。未变更业务逻辑、数据库、课程manifest、旧release、学生目录或JupyterHub/Nginx/Postgres配置。

## 测试

- Host unit：142项，137 PASS、5项因宿主缺SQLAlchemy而SKIP。
- `tests.unit.test_homepage_version`：标题和首页可见版本号断言PASS。
- 候选Portal容器内Jinja模板解析、版本内容检查PASS。
- 发布后Portal健康检查healthy；本机`/healthz`和公网首页HTTP PASS，返回HTML包含`AI Contest Lab v0.7`。

## 部署

- 仅重建并替换Portal服务（`--no-deps`），Hub/Nginx/Postgres和两台运行中的学生Notebook容器未重启。
- 候选镜像先以`ai-contest-portal:v0.7`构建；随后retag为Compose现有默认`ai-contest-portal:dev`（未修改`.env`），生产Portal运行该镜像ID：`sha256:ea759ffcdd89398f969629ce147f49a1357b460682bdb61967210c46ccbfddd4`。
- 回滚tag：`ai-contest-portal:rollback-home-title-v07-20261130T160000Z`，对应部署前镜像`sha256:57a89948e83eba53c7e9efc8824fb3d10b121091a56e9bcfb512bd8d4a28182e`。
- 无数据库迁移/Seeder运行/学生文件改动。部署前后课程manifest及数据目录保持不变。

## 后续“全部重启”操作

用户随后明确要求全部重启。操作前`docker ps`显示仅4个Compose服务运行，未发现`nb-*`学生Notebook容器；按Postgres → Portal → JupyterHub → Nginx顺序逐项重启并等待健康检查。四项均恢复运行；Postgres、Portal、JupyterHub为healthy，Nginx经本机`/healthz` HTTP 200确认。公网首页重启后仍显示v0.7。没有清理/删除容器卷或数据，也未重建学生Home。

## 回滚

```bash
cd /home/wubin/github/ai-contest-lab
sg docker -c "docker tag ai-contest-portal:rollback-home-title-v07-20261130T160000Z ai-contest-portal:dev && docker compose up -d --no-deps --no-build portal"
```
