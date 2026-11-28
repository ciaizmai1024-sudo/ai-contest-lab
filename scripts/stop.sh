#!/usr/bin/env bash
# Stops platform services only. Student notebook containers are kept (they hold running kernels);
# use scripts/stop.sh --notebooks to also stop them (data volumes are never removed).
source "$(dirname "$0")/lib.sh"; load_env
dc stop nginx jupyterhub portal postgres
if [ "${1:-}" = "--notebooks" ]; then
  docker ps -q --filter "name=^nb-" | xargs -r docker stop
fi
