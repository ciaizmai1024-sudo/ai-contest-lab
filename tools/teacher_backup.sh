#!/usr/bin/env bash
# Teacher materials are NOT student-visible on the server, but they were pushed to the public
# GitHub repository until V0.2. This script keeps a second copy outside the student repo.
#
#   tools/teacher_backup.sh /srv/teacher-backups        # local tar.gz backup (default target)
#   tools/teacher_backup.sh /srv/teacher-backups --push git@github.com:me/ai-contest-lab-teacher.git
#
# The archive contains teacher_resources/ only. Student work data (data/users) is never included.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:?usage: tools/teacher_backup.sh <backup-dir> [--push <git-url>]}"
STAMP="$(date +%Y%m%d_%H%M%S)"
mkdir -p "$DEST"
tar --exclude='__pycache__' -czf "$DEST/teacher_resources-$STAMP.tar.gz" -C "$ROOT" teacher_resources
sha256sum "$DEST/teacher_resources-$STAMP.tar.gz" > "$DEST/teacher_resources-$STAMP.sha256"
echo "已备份: $DEST/teacher_resources-$STAMP.tar.gz"
if [ "${2:-}" = "--push" ] && [ -n "${3:-}" ]; then
  TMP="$(mktemp -d)"
  git init -q "$TMP/teacher" && cp -r "$ROOT/teacher_resources" "$TMP/teacher/" \
    && git -C "$TMP/teacher" add -A >/dev/null \
    && git -C "$TMP/teacher" -c user.name=teacher -c user.email=teacher@local commit -qm "teacher resources $STAMP" \
    && git -C "$TMP/teacher" push -f "$3" HEAD:master
  echo "已推送到私有教师仓库: $3"
  rm -rf "$TMP"
fi
