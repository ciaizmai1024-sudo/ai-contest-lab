#!/usr/bin/env bash
# 只读环境探测, 不修改系统。
set -u
PORTS="${*:-80 443 5432 6379}"
echo "== OS =="; grep PRETTY /etc/os-release; uname -r
echo "== CPU/MEM/DISK =="; lscpu | grep -E 'Model name|^CPU\(s\)'; free -h | sed -n 2p; df -h / | tail -1
echo "== IP =="; ip -4 -o addr | awk '{print $2,$4}'
echo "== GPU =="; nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version --format=csv,noheader 2>&1 || echo "no nvidia-smi"
echo "== Docker =="
if command -v docker >/dev/null; then docker version --format '{{.Server.Version}}' 2>&1; docker compose version 2>&1
  docker info 2>/dev/null | grep -i -E 'runtimes|Default Runtime'
else echo "MISSING: docker"; fi
echo "== Port conflicts =="
rc=0
for p in $PORTS; do
  if ss -lnt "( sport = :$p )" | tail -n +2 | grep -q .; then echo "CONFLICT: port $p in use"; rc=1; else echo "free: $p"; fi
done
exit $rc
