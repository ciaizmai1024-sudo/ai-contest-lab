#!/usr/bin/env bash
# Shared helpers. Sourced by all scripts.
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
log()  { printf '[%s] %s\n' "$(date '+%F %T')" "$*"; }
die()  { log "ERROR: $*" >&2; exit 1; }
load_env() {
  [ -f .env ] || die ".env 不存在，请先运行 scripts/install.sh"
  set -a; . ./.env; set +a
}
dc() {
  if docker info >/dev/null 2>&1; then docker compose "$@"
  else die "当前用户无法访问 Docker（请确认已加入 docker 组并重新登录）"; fi
}
