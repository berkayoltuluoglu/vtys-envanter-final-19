#!/usr/bin/env bash
set -euo pipefail
VTYS_FINAL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f /tmp/vtys-final-db.json && -x /tmp/vtys-final-venv/bin/python ]]; then
    export VTYS_DB_CONFIG=/tmp/vtys-final-db.json
    VTYS_PYTHON=/tmp/vtys-final-venv/bin/python
else
    VTYS_PYTHON="${VTYS_PYTHON:-python3}"
fi
printf 'Uygulama adresi: http://127.0.0.1:8190\nZaten açıksa bu adresi tarayıcıda açabilirsiniz.\n'
exec "$VTYS_PYTHON" "$VTYS_FINAL_DIR/uygulama/app.py" --port 8190
