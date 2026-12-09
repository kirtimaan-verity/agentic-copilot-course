#!/usr/bin/env bash
# ============================================================
# Course setup: run once after cloning, from the repository root.
#   bash scripts/setup.sh
# Works on macOS, Linux and Windows 11 (Git Bash). Exits 0 only if
# every step succeeded.
# ============================================================
set -euo pipefail

GREEN='\033[0;32m'; RED='\033[0;31m'; NC='\033[0m'
ok()   { echo -e "${GREEN}OK${NC}   $1"; }
fail() { echo -e "${RED}FAIL${NC} $1"; exit 1; }

cd "$(dirname "$0")/.."
echo "Setting up the course repository in: $(pwd)"

echo "== Prerequisites =="
command -v node >/dev/null || fail "node not found (need 22+, 24 LTS recommended)"
NODE_MAJOR=$(node -p 'process.versions.node.split(".")[0]')
[ "$NODE_MAJOR" -ge 22 ] || fail "node $(node -v) is too old (need 22+)"
ok "node $(node -v)"
PY=""
for cand in python3.13 python3.12 python3.11 python3 python; do
  if command -v "$cand" >/dev/null && "$cand" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    PY=$cand; break
  fi
done
[ -n "$PY" ] || fail "Python 3.11+ is required (python3 --version is too old or missing)"
ok "$($PY --version)"
command -v git >/dev/null || fail "git not found"; ok "git $(git --version | awk '{print $3}')"
command -v gh >/dev/null && ok "gh $(gh --version | head -1 | awk '{print $3}')" || echo "  note: gh not found (needed from Day 2)"

echo "== Node dependencies =="
npm install --no-audit --no-fund >/dev/null || fail "npm install failed"
ok "npm install (api, web-app)"
npx playwright install chromium >/dev/null || fail "Playwright browser download failed"
ok "Playwright Chromium"

echo "== Python dependencies =="
[ -d .venv ] || $PY -m venv .venv
if [ -f .venv/Scripts/activate ]; then source .venv/Scripts/activate; else source .venv/bin/activate; fi
python -m pip install -q --upgrade pip >/dev/null
python -m pip install -q -r requirements.txt || fail "pip install failed"
ok "Python packages in .venv"

echo "== Database and environment =="
node db/seed.js --clean >/dev/null || fail "database seed failed"
ok "db/app.db seeded"
[ -f .env ] || cp .env.example .env
ok ".env present"

echo "== Smoke test =="
node api/server.js >/dev/null 2>&1 &
API_PID=$!
trap 'kill $API_PID 2>/dev/null || true' EXIT
for _ in $(seq 1 20); do
  curl -fs http://localhost:3001/health >/dev/null 2>&1 && break
  sleep 0.5
done
API_BASE_URL=http://localhost:3001 python -m pytest tests/api/test_health.py -q >/dev/null || fail "the API health test failed"
ok "API starts and tests/api/test_health.py passes"

echo
echo -e "${GREEN}Setup complete.${NC} Bring this terminal output to Day 1 if anything failed."
