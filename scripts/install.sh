#!/usr/bin/env bash
# Idempotent installer. Never stops existing host services; never deletes data.
source "$(dirname "$0")/lib.sh"
command -v docker >/dev/null || die "未安装 docker"
docker compose version >/dev/null || die "未安装 docker compose v2"

if [ ! -f .env ]; then
  log "生成 .env（含随机密钥，权限600）"
  umask 077
  cat > .env <<ENV
DATA_DIR=${PROJECT_DIR}/data
HTTP_PORT=${HTTP_PORT:-80}
SERVER_HOST=$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}' || echo 127.0.0.1)
DOCKER_NETWORK=ai-contest-network
DOCKER_SUBNET=172.28.10.0/24
HUB_IP=172.28.10.10
IMAGE_TAG=dev
COOKIE_SECURE=0
POSTGRES_PASSWORD=$(openssl rand -hex 24)
PORTAL_SECRET_KEY=$(openssl rand -hex 32)
INTERNAL_TOKEN=$(openssl rand -hex 32)
PROXY_AUTH_TOKEN=$(openssl rand -hex 32)
JUPYTERHUB_CRYPT_KEY=$(openssl rand -hex 32)
GATEWAY_TOKEN=$(openssl rand -hex 32)
NB_CPU_MEM_LIMIT=2G
NB_CPU_LIMIT=2
ENV
fi
load_env

# Port conflict check (report only; never stop an existing service)
if ss -lnt "( sport = :${HTTP_PORT} )" | tail -n +2 | grep -q . ; then
  if ! docker ps --format '{{.Names}}' | grep -q '^ai-contest-lab-nginx'; then
    die "端口 ${HTTP_PORT} 已被其他服务占用。请在 .env 中修改 HTTP_PORT 后重试，本脚本不会停止现有服务。"
  fi
fi

mkdir -p "$DATA_DIR"/{postgres,hub,users,courses,datasets,exams,submissions,teacher_answers,backups,logs,secrets}
chmod 700 "$DATA_DIR/teacher_answers" "$DATA_DIR/secrets"
chmod 700 "$DATA_DIR/postgres" 2>/dev/null || true

log "构建镜像（首次较慢）"
dc --profile build build portal jupyterhub notebook-cpu
log "启动核心服务"
dc up -d postgres portal jupyterhub nginx

log "等待服务健康"
for i in $(seq 1 60); do
  if curl -fs "http://127.0.0.1:${HTTP_PORT}/" >/dev/null 2>&1; then break; fi
  sleep 3
done
curl -fs "http://127.0.0.1:${HTTP_PORT}/" >/dev/null || die "门户未就绪，请运行 scripts/status.sh 与 docker compose logs 排查"

ADMIN_FILE="$DATA_DIR/secrets/initial_admin.txt"
if ! dc exec -T portal python -c "import sys;from sqlalchemy import text;from app.db import engine;c=engine.connect();sys.exit(0 if c.execute(text(\"select count(*) from users where role in ('teacher','admin')\")).scalar() else 1)"; then
  umask 077
  openssl rand -base64 18 | tr -dc 'A-Za-z0-9' | head -c 12 > "$ADMIN_FILE"
  dc exec -T portal python -m app.cli add-user --username admin --name "系统管理员" --role admin --password-file - < "$ADMIN_FILE" >/dev/null
  log "已创建初始管理员 admin，初始密码保存在 $ADMIN_FILE（权限600），请登录后立即修改"
fi
log "部署完成。学生入口: http://${SERVER_HOST:-127.0.0.1}:${HTTP_PORT}/  Notebook: /hub/"
