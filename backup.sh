#!/bin/bash
# Schlage App — SQLite Backup Script
# Run via cron: 0 3 * * * /data/.openclaw/workspace/projects/schlage-app/backup.sh >> logs/backup.log 2>&1

APP_DIR="/data/.openclaw/workspace/projects/schlage-app"
BACKUP_DIR="${APP_DIR}/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_PATH="${APP_DIR}/data/schlage.db"

mkdir -p "${BACKUP_DIR}"

if [ -f "${DB_PATH}" ]; then
    sqlite3 "${DB_PATH}" ".backup '${BACKUP_DIR}/schlage_${DATE}.db'"
    find "${BACKUP_DIR}" -name "schlage_*.db" -mtime +7 -delete
    echo "[$(date)] Backup complete: schlage_${DATE}.db"
else
    echo "[$(date)] ERROR: Database not found at ${DB_PATH}"
    exit 1
fi