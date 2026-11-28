#!/usr/bin/env bash
# Usage: scripts/create_teacher.sh <username> <display_name>   (password read from stdin, hidden prompt)
source "$(dirname "$0")/lib.sh"; load_env
[ $# -ge 1 ] || die "用法: $0 <账号> [姓名]"
read -rsp "输入新教师密码(至少8位): " PW; echo
printf '%s\n' "$PW" | dc exec -T portal python -m app.cli add-user --username "$1" --name "${2:-}" --role teacher --password-file -
