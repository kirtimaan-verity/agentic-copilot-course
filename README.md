# Agentic AI for Automation Engineers with GitHub Copilot

The course repository for the six-day programme by Verity Training Experts. It holds a small Task Manager application and its starting test suite. Over the six days you add the instructions, prompt files, agents, MCP servers, orchestrator and CI gate yourself. The Lab Guide tells you what to build and where.

## What is here

| Path | What it is |
|---|---|
| `api/` | Task Manager REST API (Node.js, Express, SQLite) on port 3001. The contract is `api/openapi.yaml` |
| `web-app/` | Task Manager web app (React, Vite) on port 3000 |
| `db/` | Schema and seed script. The database is `db/app.db`, created by the seed |
| `tests/api/`, `tests/db/` | pytest suites for the API and the database constraints |
| `tests/web/` | Playwright specs and page objects |
| `lab-guide/` | Step-by-step lab instructions, one file per day — start with [lab-guide/day1.md](lab-guide/day1.md) |

Two older test files, `tests/web/legacy-task-list.spec.ts` and `tests/api/test_legacy_task_checks.py`, are kept with known problems for the Lab 03 review. They pass; leave them as they are.
| `docs/user-stories/` | The user stories the labs test against |
| `docs/component-owners.md` | Who owns each component, used when a release criterion fails |
| `scripts/setup.sh` | One-time setup and smoke test |

## Prerequisites

Node.js 24 LTS (22 or later), Python 3.11+, Git, the GitHub CLI (`gh`), VS Code with GitHub Copilot and Copilot Chat. On Windows 11, run every command in **Git Bash**.

## Set up (before Day 1)

```bash
git clone <your copy of this repository> ~/agentic-copilot-course
cd ~/agentic-copilot-course
bash scripts/setup.sh
```

The script installs the Node and Python dependencies and the Playwright Chromium browser, seeds the database, then starts the API and runs one test. It must finish with **Setup complete**.

## Run the application and the tests

```bash
source .venv/bin/activate            # Windows Git Bash: source .venv/Scripts/activate
node api/server.js &                 # API on http://localhost:3001
npm run dev                          # web app on http://localhost:3000

python -m pytest tests/ -q           # API and DB tests (the API must be running)
npx playwright test tests/web/       # starts the API and web app itself if they are not running
```

Reset the data at any time with `node db/seed.js --clean`.


----

Thank you everyone!

Thanks for session.