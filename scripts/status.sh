#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"; load_env
dc ps
echo "--- notebook containers:"; docker ps --filter "name=^nb-" --format '{{.Names}}\t{{.Status}}' || true
echo "--- health:"; curl -s -o /dev/null -w 'portal http %{http_code}\n' "http://127.0.0.1:${HTTP_PORT}/" || true
