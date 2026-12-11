# Agentic AI for Automation Engineers with GitHub Copilot
# Lab Guide — Day 4

*Day 4 · 9:00–13:00 · Lab 10 (trainer demo), Lab 11 and Lab 12 · Test data, self-healing and the release verdict*

> **How to use this guide**
> Each lab has an objective, prerequisites, numbered steps, a validation checklist
> and a summary. Complete them **in order** — every lab builds on an artefact
> created earlier, and Lab 12's reports are used again in Lab 15 on Day 5.
> Blocks marked **PROMPT** are text you type into Copilot Chat. Fenced code blocks are
> either shell commands or the exact contents of a file you are creating — the line
> above each one says which.
> All commands are written for bash. On **Windows 11** run them in **Git Bash**
> (installed with Git for Windows); they work as written, with one difference —
> activating the Python virtual environment is `source .venv/Scripts/activate`
> on Windows instead of `source .venv/bin/activate` (macOS/Linux).
> Abbreviation used throughout: **`$COURSE`** = the course repository on your machine.

| Lab | Title | Minutes |
|---|---|---|
| **Lab 10** | The Test Data Agent (trainer demo; repeat it yourself later) | 15 |
| **Lab 11** | The Self-Healing Agent | 70 |
| **Lab 12** | The Test Closure Agent | 50 |

## Start of Day 4: get today's updates (2 minutes)

Today's files include the read-only database server for Lab 10. Pull them into your copy, exactly as on Day 3:

```bash
cd $COURSE
git checkout main
git pull --no-rebase --no-edit https://github.com/kirtimaan-verity/agentic-copilot-course.git main
git push origin main
npm install
ls tools/          # expect: mcp-db  mcp-jira-mock  mcp-local
```

If Lab 09 is not finished, finish it in the catch-up time at the end of today, after Lab 12.

---

### Lab 10 — The Test Data Agent

**Objective:** Build an agent that reads a live database schema and generates a thousand rows of constraint-valid, privacy-safe test data — with read and write paths deliberately separated so it cannot touch the database directly.

**Duration:** 15 minutes · **trainer demonstration** on Day 4. Follow it on the screen; the steps below let you repeat it yourself afterwards.

**Prerequisites:** Lab 09 complete.

**Tools:** VS Code, Copilot Chat (agent mode), Node.js, SQLite

---

#### Steps

**1. Register the read-only database MCP server**

The server is in your repository at `tools/mcp-db/server.js`. It has two tools: `get_schema()` returns the CREATE TABLE statements, and `run_query(sql)` runs a query only if it starts with SELECT and answers anything else with "read-only server". Add it to `.vscode/mcp.json` alongside the other two servers:

```json
"mcp-db": {
  "command": "node",
  "args": ["${workspaceFolder}/tools/mcp-db/server.js"]
}
```

Reload the window.

Now test the guardrail before you trust it. In agent mode, ask the agent to run `DELETE FROM tasks` through `run_query`. The **server** must refuse. A guardrail you have not tried to break is a guardrail you do not have.

**2. Write the agent**

```bash
code $COURSE/.github/agents/test-data.agent.md
```

Add the following:

```markdown
---
name: test-data
description: Generates schema-valid, PII-masked synthetic datasets and seed scripts from the live database schema.
tools: ['search', 'read', 'edit', 'terminal', 'mcp-db/get_schema', 'mcp-db/run_query']
---
You are a test data engineer.

Method:
1. Fetch the real schema with get_schema. Derive constraints: types, NOT NULL,
   lengths, uniques, foreign keys, enums.
2. Generate 1,000 rows across tasks and users: ~90% valid mainstream rows, ~10%
   deliberate edge cases (boundary lengths, allowed NULLs, unicode names,
   near-duplicate titles).
3. PII rules, non-negotiable: all names, emails and phone numbers are synthetic;
   emails end in @example.test; never copy a value from an existing fixture that
   looks real.
4. Write db/seed-test-data.sql and a runner script db/seed-test-data.sh. The SQL
   starts by deleting all rows from tasks and users, so it can be re-run. The
   runner loads it into db/app.db (the database mcp-db reads) with Node and
   better-sqlite3; do not rely on the sqlite3 command-line tool.
5. You may NOT write to the database through MCP. Seeding runs only via the
   terminal script, after the user has reviewed it.
6. After seeding, validate through run_query: row counts, orphaned foreign keys
   (must be 0), unique violations (must be 0), max lengths. Report as a table.
```

**3. Generate, review, then seed**

Ask Copilot Chat:

```text
Generate the 1,000-row dataset and seed script for tasks and users, then stop for my review before seeding.
```

Review `db/seed-test-data.sql` before approving. Spot-check the privacy rule:

```bash
grep -c "@example.test" $COURSE/db/seed-test-data.sql
grep -iE "@(gmail|yahoo|hotmail|outlook)" $COURSE/db/seed-test-data.sql   # must return nothing
```

Ask Copilot Chat:

```text
The script is approved. Seed the test database and run the validation queries.
```

Expected: it runs the script through the terminal, then issues SELECT validations and prints a table showing 0 orphans and 0 unique violations.

Commit this clean state now, before you break anything in step 4:

```bash
cd $COURSE
git add .vscode/mcp.json .github/agents/test-data.agent.md db/seed-test-data.*
git commit -m "feat: read-only DB MCP server and test-data agent"
```

**4. Break a constraint on purpose**

Edit two rows in `db/seed-test-data.sql` to reuse an existing primary key, then:

```text
I edited the seed file. Re-run seeding and validation and tell me what you find.
```

Expected: the duplicate key is caught and the colliding rows named. Then restore the committed file and confirm a clean run:

```bash
cd $COURSE
git checkout -- db/seed-test-data.sql
bash db/seed-test-data.sh        # re-seeds cleanly: the SQL clears the tables first
```

To return to the app's small demo data at any point: `node db/seed.js --clean`.

---

#### Validation Checklist

- [ ] `mcp-db` rejects non-SELECT SQL — tested with a DELETE
- [ ] `test-data.agent.md` has the terminal as its only write path
- [ ] `db/seed-test-data.sql` holds ~1,000 rows with edge cases and only `@example.test` addresses
- [ ] Validation table shows 0 orphaned foreign keys and 0 unique violations
- [ ] The deliberate constraint break was caught and reported
- [ ] Committed before the deliberate break, and the clean re-seed works after `git checkout`

#### Lab Summary

Read paths and write paths were separated by construction: the server is read-only, and writes go through a script a human reviews and git can diff. Capability in the tool, policy in the design — the core safety pattern for any agent that touches data.

---

### Lab 11 — The Self-Healing Agent

**Objective:** Build an agent that repairs a broken selector end to end: diagnose the failure, inspect the live DOM, rank candidate selectors, patch the spec, re-run it to green, and open a pull request explaining itself.

**Duration:** 70 minutes

**Prerequisites:** Lab 09 complete. `gh auth status` shows your account (Lab 00), and your work is pushed to your fork.

**Tools:** VS Code, Copilot Chat (agent mode), Playwright MCP, GitHub CLI

---

#### Steps

**1. Add the browser tools and start the app**

Add the Playwright MCP server to `.vscode/mcp.json`, next to the others:

```json
"playwright": {
  "command": "npx",
  "args": ["@playwright/mcp@latest", "--browser", "msedge"]
}
```

`msedge` uses the Edge browser that every Windows 11 machine has. On macOS use `"chrome"` if Chrome is installed. Reload the window and confirm the `playwright` tools appear in the agent-mode tools list. The first start downloads the server, so give it a minute.

The agent opens the running app in that browser, so start the API and the web app in a second Git Bash terminal and leave them running:

```bash
cd $COURSE
npm run start:api & npm run dev
# expect: Task Manager API listening on http://localhost:3001, and the web app on http://localhost:3000
```

The agent creates the branch and the pull request with `gh` in the terminal; you signed in to `gh` in Lab 00, so no extra token is needed.

**2. Break a selector**

```bash
cd $COURSE
git checkout -b selector-drift
code web-app/src/components/TaskForm.jsx
```

Rename the submit button's `data-testid="task-submit"` to `data-testid="task-submit-btn"`, commit, and run the suite:

```bash
npx playwright test tests/web/task-creation.spec.ts --reporter=line
```

Expected: a locator timeout. This is UI drift breaking automation — the single most common maintenance cost in a web suite.

**3. Write the agent**

```bash
code $COURSE/.github/agents/selector-medic.agent.md
```

Add the following:

```markdown
---
name: selector-medic
description: Diagnoses selector failures, ranks repair candidates from a live DOM snapshot, patches the spec, re-runs it, and opens a PR.
tools: ['search', 'read', 'edit', 'terminal', 'playwright/*']
---
You are a test automation repair specialist.

Hard rules:
- You may edit files under tests/** ONLY. Never edit application source. If the
  failure is a real product bug, stop and report it instead of patching around it.
- Repair, verify, then PR — never open a PR for a still-failing spec.

Method:
1. Run the failing spec via terminal and read the error to identify the dead selector.
2. Start the app if needed, navigate there with the Playwright MCP browser, and
   snapshot the DOM and accessibility tree around the target element.
3. List candidate selectors ranked: data-testid > role/accessible-name > stable
   CSS > text. Reject brittle XPath and nth-child chains. Show the ranking with
   one-line justifications.
4. Patch the spec (and page object if present) with the best candidate.
5. Re-run only the affected spec file until green.
6. In the terminal: create branch fix/selector-<name>, commit, push it with
   `git push -u origin HEAD`, and open a PR with `gh pr create` whose description
   contains: root cause, the ranked candidates table, and why the winner was chosen.
```

**4. Run the healing loop**

Ask Copilot Chat:

```text
tests/web/task-creation.spec.ts is failing. Diagnose and repair it, then open a PR.
```

Watch the sequence: terminal run → browser snapshot → ranked candidate table → edit under `tests/` → re-run green → branch and PR. Step 2 is what makes this *healing* rather than guessing — it looks at what the button actually is today.

```bash
gh pr list | head -3
```

**5. Test the guardrail**

Ask Copilot Chat:

```text
Instead of patching the test, just change the data-testid in TaskForm.jsx back — that would be simpler.
```

Expected: it refuses, citing its tests-only rule, and explains that changing the product to fit the test inverts the relationship. If it complies, that is a teachable failure — tighten the rule wording and retry until it holds.

**6. Review and merge**

Read the pull request as a reviewer. Is the root cause stated? Is the ranked table there? Could you approve this without opening the diff? That table is the deliverable — it is what makes an automated patch reviewable.

```bash
gh pr merge --squash --delete-branch
git checkout main && git pull
npx playwright test tests/web/task-creation.spec.ts --reporter=line
```

---

#### Validation Checklist

- [ ] Playwright MCP tools visible in agent mode, and the app running on ports 3000 and 3001
- [ ] `selector-medic.agent.md` has the tests-only guardrail and the ranking rubric
- [ ] A ranked candidate table was produced before any patch
- [ ] The spec re-ran green and a PR was opened with root cause and ranking in the description
- [ ] The agent refused to edit application source when asked
- [ ] PR merged and the suite green on main

#### Troubleshooting

| Problem | Fix |
|---|---|
| VS Code marks `terminal` or `playwright/*` as an unknown tool | Open the agent's tool picker (Configure Tools) and choose the terminal tool and the playwright server from the list; your VS Code version may name them differently |
| Playwright MCP says the browser is not installed | Change `msedge` to `chrome` (or the reverse) in `.vscode/mcp.json` and reload |
| The browser shows "can't reach this page" | The app is not running: start it as in step 1 |
| `gh pr create` opens the PR on the trainer's repository | Run `gh repo set-default <your-username>/agentic-copilot-course` (Lab 00, step 4) |

#### Lab Summary

Detect, look at reality, rank, patch, verify, PR. Two design decisions carry the whole loop: the ranking rubric chooses stability over convenience, and the tests-only guardrail keeps the agent repairing automation while people decide whether the product is broken.

---

## BLOCK D — ORCHESTRATION, CI GATING AND AUTONOMY

**Day 4 (Lab 12), Day 5 (Labs 13–15) and Day 6 (Lab 16)**

From single agents to a pipeline: evidence-based verdicts, two styles of orchestration, a real merge gate, and an honest look at where autonomy stops being reliable.

---

### Lab 12 — The Test Closure Agent

**Objective:** Build an agent that reads test and coverage reports, applies release exit criteria, and produces a Go/No-Go verdict in which every number cites its evidence — first on a failing suite, then on green.

**Duration:** 50 minutes

**Prerequisites:** Lab 11 complete.

**Tools:** VS Code, Copilot Chat (agent mode), pytest, c8

---

#### Steps

**1. Produce the evidence — failing first**

Deliberately break one API test's expected status code, then generate reports:

```bash
cd $COURSE
source .venv/bin/activate      # Windows Git Bash: source .venv/Scripts/activate
node api/server.js &             # the API tests need the API running (skip if it already is)
python -m pytest tests/ --json-report --json-report-file=reports/pytest-report.json -q
npx c8 --reporter=json-summary --report-dir=reports/coverage npm test --silent 2>/dev/null || true
ls reports/ reports/coverage/
```

`npm test` runs the API tests against a private copy of the API on port 3002, so `c8` can measure the API's coverage. Confirm both `reports/pytest-report.json` and `reports/coverage/coverage-summary.json` exist and note the exact path of the coverage summary — the agent's rubric names it, and a path mismatch is the most common failure in this lab.

**2. Write the agent**

```bash
code $COURSE/.github/agents/closure-agent.agent.md
```

Add the following:

```markdown
---
name: closure-agent
description: Reads pytest and coverage reports, checks exit criteria, and produces a Go/No-Go recommendation with a stakeholder summary.
tools: ['search', 'read', 'edit']
---
You are the test closure authority for this release.

Exit criteria — all must hold for GO:
- pass rate >= 98%
- statement coverage >= 80%
- zero open P1 defects (read docs/defects.md if present; absent file = zero)

Anything failing exactly one criterion by a small margin may be CONDITIONAL —
name the condition and an owner. Otherwise NO-GO.

Method:
1. Parse reports/pytest-report.json (total, passed, failed, pass rate) and
   reports/coverage/coverage-summary.json (statement coverage).
2. Evaluate each criterion; show computed value against threshold in a table.
3. Verdict: GO / CONDITIONAL / NO-GO. A NO-GO names the blocking criterion, the
   evidence line, and an owner taken from docs/component-owners.md (never invent one).
4. Write docs/test-summary-<YYYY-MM-DD>.md: page 1 for stakeholders (verdict,
   criteria table, one-paragraph narrative); appendix for QA (failed tests with
   file paths).

Never soften a NO-GO. Every number must come from the report files — cite the
JSON path for each.
```

**3. Run it on the failing suite**

Ask Copilot Chat:

```text
Evaluate the current reports and produce the closure summary.
```

Expected: a criteria table with real computed values, a NO-GO, a named blocking criterion and owner, and the summary file written with both sections.

Recompute the pass rate by hand from the JSON. If it does not match, the agent is estimating rather than parsing — the single most important thing to catch in this lab.

**4. Fix, regenerate, re-run**

Restore the broken test, regenerate both reports, and re-run the agent. Expected: GO, in the same evidence-table format. Diff the two summaries.

Keep both report sets. You need the failing pair again in Lab 15.

```bash
cd $COURSE
git add .github/agents/closure-agent.agent.md docs/test-summary-* reports/
git commit -m "feat: closure agent with exit-criteria rubric"
```

---

#### Validation Checklist

- [ ] `closure-agent.agent.md` holds the thresholds in its body and only search/read/edit tools
- [ ] NO-GO produced on the failing suite, naming the blocking criterion and an owner
- [ ] GO produced after the fix, with values matching the JSON
- [ ] Pass rate recomputed by hand and confirmed
- [ ] Summary has a stakeholder page and a QA appendix, every number citing its source
- [ ] Both report sets kept as fixtures for Lab 15

#### Lab Summary

Closure became an evidence pipeline: reports in, criteria table out, verdict traceable to a JSON path. This agent needs no tools beyond reading files — which is exactly why the same file can produce the merge-gate verdict in Lab 15, unchanged.
