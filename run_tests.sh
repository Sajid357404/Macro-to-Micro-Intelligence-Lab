#!/usr/bin/env bash
set -euo pipefail

echo "=== Running Backend Pytest Suite ==="
cd "$(dirname "$0")/../backend"
PYTHONPATH=. python3 -m pytest -v tests/

echo "=== Verifying Alembic Database Migration ==="
DATABASE_URL="sqlite:///./ci_verify_tmp.db" python3 -m alembic upgrade head
rm -f ci_verify_tmp.db

echo "=== All Backend Checks Passed ==="
