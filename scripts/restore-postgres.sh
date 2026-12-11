#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[[ -f .env ]] || { echo "Missing .env"; exit 1; }
[[ $# -eq 1 && -s "$1" ]] || { echo "Usage: scripts/restore-postgres.sh <backup.dump>"; exit 2; }
echo "WARNING: this overwrites database objects in the target LifeOS database."
read -r -p "Type RESTORE to continue: " confirm
[[ "$confirm" == "RESTORE" ]] || { echo "Restore cancelled."; exit 1; }
cat "$1" | docker compose --env-file .env exec -T postgres sh -c 'pg_restore --clean --if-exists --no-owner --single-transaction --username "$POSTGRES_USER" --dbname "$POSTGRES_DB"'
echo "Restore completed. Verify application data and Flyway migration state."
