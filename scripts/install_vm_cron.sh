#!/usr/bin/env bash
set -euo pipefail

# Install a safe daily headless VM cron entry wrapped with flock so 4 vCPU renders never overlap or OOM.
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOCK_FILE="/tmp/yt_studio_batch.lock"
LOG_FILE="$PROJECT_DIR/logs/cron_batch.log"
mkdir -p "$PROJECT_DIR/logs"

CRON_LINE="0 3 * * * /usr/bin/flock -n $LOCK_FILE $PROJECT_DIR/.venv/bin/python $PROJECT_DIR/scripts/run_batch.py 3 --concurrency=2 >> $LOG_FILE 2>&1"

if [[ "${1:-}" == "--print-only" ]]; then
  echo "$CRON_LINE"
  exit 0
fi

(crontab -l 2>/dev/null | grep -v "yt_studio_batch.lock" || true; echo "$CRON_LINE") | crontab -
echo "[install_vm_cron] Installed daily flock-protected cron job:"
echo "  $CRON_LINE"
