#!/usr/bin/env bash
# npm test: start a private API on port 3002, run the API tests against it,
# then stop it. Run under c8 to measure API coverage:
#   npx c8 --reporter=json-summary --report-dir=reports/coverage npm test
set -u
cd "$(dirname "$0")/.."
PORT=3002 node api/server.js >/dev/null 2>&1 &
API_PID=$!
for _ in $(seq 1 40); do
  curl -fs http://localhost:3002/health >/dev/null 2>&1 && break
  sleep 0.25
done
if [ -f .venv/Scripts/activate ]; then source .venv/Scripts/activate; elif [ -f .venv/bin/activate ]; then source .venv/bin/activate; fi
# test_legacy_task_checks.py hardcodes port 3001 (a planted problem for Lab 03), so it is
# left out here; it runs with the rest of the suite against the API on 3001.
API_BASE_URL=http://localhost:3002 python -m pytest tests/api -q -p no:cacheprovider \
  --ignore=tests/api/test_legacy_task_checks.py
rc=$?
kill -TERM $API_PID 2>/dev/null   # SIGTERM lets Node write its coverage data
wait $API_PID 2>/dev/null
exit $rc
