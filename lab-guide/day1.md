# Agentic AI for Automation Engineers with GitHub Copilot
# Lab Guide — Day 1

*Day 1 · 9:00–13:00 · Lab 00 to Lab 04 · Block A: Prompting and Copilot Foundations*

> **How to use this guide**
> Each lab has an objective, prerequisites, numbered steps, a validation checklist
> and a summary. Complete them **in order** — every lab from Lab 05 onward builds on
> an artefact created earlier, and Lab 06 is a hard prerequisite for everything after it.
> Blocks marked **PROMPT** are text you type into Copilot Chat. Fenced code blocks are
> either shell commands or the exact contents of a file you are creating — the line
> above each one says which.
> All commands are written for bash. On **Windows 11** run them in **Git Bash**
> (installed with Git for Windows); they work as written, with one difference —
> activating the Python virtual environment is `source .venv/Scripts/activate`
> on Windows instead of `source .venv/bin/activate` (macOS/Linux).
> Abbreviation used throughout: **`$COURSE`** = the course repository on your machine,
> `~/copilot-agents-course` (set in Lab 00, step 8).

| Lab | Title | Minutes |
|---|---|---|
| **Lab 00** | Set Up Your Environment | 30 |
| **Lab 01** | Prompting Patterns Across the Four Copilot Surfaces | 20 |
| **Lab 02** | Repository and Path-Specific Instructions | 20 |
| **Lab 03** | Build a Reusable Prompt File | 35 |
| **Lab 04** | Copilot CLI and Content Exclusions | 30 |

---

## Before Day 1

This course assumes you already work with the tools below. **None of them is taught**,
and the labs move too quickly to learn one live. Short refreshers appear inside the labs
where one depends on a prerequisite topic, but they are not standalone sessions.

| Assumed known | Expected level |
|---|---|
| VS Code 1.90+ | Command palette, extensions, integrated terminal |
| GitHub Copilot licence | Active on your GitHub account — the most common Day 1 blocker |
| GitHub CLI (`gh`) 2.50+ | Authenticated; able to clone, branch and open a pull request |
| GitHub Actions | Able to read and edit a workflow file and interpret a failed run |
| Playwright | Able to write and run a spec and read a trace |
| pytest / Python 3.11+ | Able to run a suite and read a failure |
| Node.js 24 LTS (22+) | Installed — the application and all MCP servers run on it |

> Selenium experience is accepted as equivalent background, but **every lab is executed
> in Playwright** — the course application ships Playwright specs, and Lab 11 depends on
> the Playwright browser tools.

## Lab 00 — Set Up Your Environment

**Duration:** 30 minutes · Day 1, the first lab, done together in the room

Your training VM already has the tools installed: Git with Git Bash, Node.js, Python, the
GitHub CLI, the Copilot CLI, and VS Code with the Copilot extensions. What it does not have
is you. In this lab you sign in, take your own copy of the course repository and check that
everything runs. Every lab runs in that copy, and Labs 11 and 15 need it on your GitHub account.

Run every command in this guide in **Git Bash** (Start menu → Git Bash, or a Git Bash
terminal inside VS Code), not in PowerShell or Command Prompt.

#### Steps

**1. Sign in to GitHub in three places.** Each one opens a browser page; if it asks you to
authorise your organisation, accept.

- **VS Code:** click the Accounts icon (bottom left) → **Sign in with GitHub to use GitHub
  Copilot**. The Copilot icon in the status bar becomes active.
- **GitHub CLI:**

  ```bash
  gh auth login        # GitHub.com → HTTPS → Yes (authenticate Git) → Login with a web browser
  gh auth status       # expect: Logged in to github.com account <your-username>
  ```

- **Copilot CLI:**

  ```bash
  copilot              # starts the interactive Copilot CLI
  /login               # typed inside the CLI; follow the prompt, then type /exit
  copilot -p "Reply with the word ready"        # expect a reply containing: ready
  ```

**2. Tell Git who you are.** Every commit from Lab 02 onwards carries this:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"     # the email on your GitHub account
```

**3. Fork the repository.** Open https://github.com/kirtimaan-verity/agentic-copilot-course,
click **Fork**, keep your own account as the owner and click **Create fork**. Leave it public:
Lab 15 needs branch protection, which GitHub only allows on a public repository on a free
account.

**4. Get your fork onto the VM.** Check whether the VM already has a copy:

```bash
ls ~/copilot-agents-course
```

If it lists files (`api`, `tests`, `scripts` …), point that copy at your fork:

```bash
cd ~/copilot-agents-course
git remote set-url origin https://github.com/<your-username>/agentic-copilot-course.git
```

If it says *No such file or directory*, clone your fork:

```bash
gh repo clone <your-username>/agentic-copilot-course ~/copilot-agents-course
cd ~/copilot-agents-course
```

Either way, finish with:

```bash
gh repo set-default <your-username>/agentic-copilot-course
git remote -v        # origin must show YOUR username
```

`gh repo set-default` makes `gh` commands, such as `gh pr create` in Lab 15, act on your
fork and not on the trainer's repository.

**5. Run the setup script.**

```bash
bash scripts/setup.sh
```

It installs any missing npm and pip packages and the Playwright browser, creates the
Python virtual environment, seeds the database and runs a smoke test. If the VM was prepared
with the repository it takes about a minute; otherwise several minutes. **Expected last
line:** `Setup complete`. If it stops earlier, raise a red flag; Lab 01 steps 1–3 do not need
it, so you can start them while the trainer helps.

**6. Open the repository in VS Code.**

```bash
code ~/copilot-agents-course
```

Then, from the Command Palette (`Ctrl+Shift+P`):

- **Terminal: Select Default Profile** → **Git Bash** (skip if it already is).
- **Python: Select Interpreter** → the one in `.venv`. Agent mode uses it when it runs pytest.

**7. Check Actions on your fork.** GitHub can leave workflows off on a new fork. Open your
fork's **Actions** tab; if it shows a button to enable workflows, click it. Lab 15 needs
Actions running.

**8. Set `$COURSE`** in every new terminal, or add it to `~/.bashrc`:

```bash
echo 'export COURSE=~/copilot-agents-course' >> ~/.bashrc && source ~/.bashrc
```

#### Validation Checklist

- [ ] `gh auth status` shows your account, and `copilot -p "Reply with the word ready"` replies with `ready`
- [ ] `git config user.email` prints your email
- [ ] Your fork exists, `git remote -v` shows your username, and `gh repo set-default` is done
- [ ] `bash scripts/setup.sh` ended with `Setup complete`
- [ ] VS Code is open on the folder, the Copilot icon is active, the terminal is Git Bash and the interpreter is `.venv`

#### Troubleshooting

| Symptom | Fix |
|---|---|
| A browser page asks you to authorise an organisation | Click **Authorize**; your Copilot seat comes through that organisation |
| `copilot` says you have no Copilot access | Red flag: either your seat is not assigned or the organisation has the Copilot CLI turned off |
| GitHub will not let you fork, or the fork cannot be public | Red flag: your account type may not allow public repositories |
| `setup.sh` fails while downloading | Red flag: a proxy or blocked site; the trainer takes it to the VM team |
| `git push` later asks for a password | Run `gh auth login` again and answer **Yes** to "Authenticate Git" |

---

## BLOCK A — PROMPTING AND COPILOT FOUNDATIONS

**Day 1**

Four short labs on how Copilot reads context and how you steer it. Everything you build in Blocks B–D is a rubric written in prose, so these mechanics are the foundation for the rest of the course.

---

### Lab 01 — Prompting Patterns Across the Four Copilot Surfaces

**Objective:** Generate the same test through inline chat, edit mode, Copilot Chat and agent mode, then score the four outputs — so you can choose the right surface deliberately rather than by habit.

**Duration:** 20 minutes

**Prerequisites:** Lab 00 done (steps 1–3 can start while `setup.sh` is still running). Copilot icon in the VS Code status bar is white (active).

**Tools:** VS Code 1.90+, GitHub Copilot, Copilot Chat

---

#### Steps

**1. Inline chat — ask in place**

Open `tests/api/test_task_creation.py`. Put the cursor at the top of the file and press `Ctrl+I` (Windows/Linux) or `Cmd+I` (macOS). Type:

```text
Generate a pytest test for POST /tasks that asserts: status 201, the response body contains the submitted title, and the id field is a positive integer. Use the API_BASE_URL environment variable.
```

Review the suggestion and accept it. Note how much context Copilot had: the open file and the cursor position, nothing more.

**2. Edit mode — multi-file changes as a reviewable diff**

Open `tests/web/task-creation.spec.ts` and press `Ctrl+Shift+I` / `Cmd+Shift+I` (or Command Palette → "Copilot: Open Edit Session"). Type:

```text
Create a Playwright test for the task creation form: navigate to the dashboard, click New Task, fill the title with "Buy groceries", set priority to High, submit, and assert the task appears in the list with the correct title and priority badge.
```

Copilot proposes a diff rather than inserting text. Read the diff before accepting — this reviewability is the reason to prefer edit mode for anything touching more than one place.

**3. Copilot Chat — maximum control over the specification**

Create `tests/api/test_task_validation.py` and, with the file open, ask Copilot Chat:

```text
Generate pytest tests for task creation validation:
1. test_create_task_missing_title_returns_400
2. test_create_task_title_too_long_returns_400 (title = 201 characters)
3. test_create_task_past_due_date_returns_400
4. test_create_task_invalid_priority_returns_400

For each: use requests.post(), assert the status code, and assert the error message field in the response body. Read API_BASE_URL from os.environ.
```

Copy the generated code into the file. Chat gives you the most control because you name every case — but nothing is applied for you.

**4. Agent mode — let Copilot choose its own steps**

The API tests call the running API, so start it first in a second terminal and leave it running:

```bash
cd $COURSE
npm run start:api      # expect: Task Manager API listening on http://localhost:3001
```

Then open Copilot Chat and switch the mode selector to **Agent**. Ask:

```text
Run the API test suite, find any failing tests in tests/api/, and fix them.
```

Watch what changes: agent mode reads files, runs commands and edits on its own, showing each tool call. You approve actions rather than dictating steps. This is the surface the rest of the course builds on.

What it finds depends on your repository: most often it is one of the tests you generated in step 3. If every test passes, agent mode reports that there is nothing to fix. That is a correct result, and the tool-call trail is still what you are here to read. If it runs pytest and reports missing modules, it is not using the course's Python environment: tell it to run `.venv/Scripts/python -m pytest` (macOS/Linux: `.venv/bin/python`).

**5. Score the four outputs**

Add this header comment to each generated file and fill it in honestly:

```python
# Surface: [inline chat / edit mode / chat / agent mode]
# Quality 1-5:
# Manual fixes needed:
# When I would choose this surface again:
```

Compare them as a group. The pattern most people find: inline chat is fastest for one function, edit mode is best when the change spans files, chat wins when you must specify exact cases, and agent mode is the only one that can act on its own.

---

#### Validation Checklist

- [ ] A test generated through each of the four surfaces exists
- [ ] No generated file hardcodes a URL — all read `API_BASE_URL` or `BASE_URL` from the environment
- [ ] Each file carries the scoring comment, completed
- [ ] You can state in one sentence when you would pick each surface

#### Troubleshooting

| Problem | Fix |
|---|---|
| `Ctrl+I` does nothing | The GitHub Copilot Chat extension is missing — Copilot alone is not enough |
| Edit mode not offered | Update VS Code to 1.90+ and Copilot Chat to the latest version |
| Agent mode absent from the mode selector | Update the Copilot Chat extension; agent mode is a recent addition |

#### Lab Summary

Four surfaces, one task, four different amounts of control and autonomy. Agent mode is where this course lives — but the other three remain the right tool most of the time, and knowing which to reach for is the difference between fast and thrashing.

---

### Lab 02 — Repository and Path-Specific Instructions

**Objective:** Write the instruction files that make Copilot follow your conventions by default, including path-specific rules that apply different standards to Python and TypeScript tests in the same repository.

**Duration:** 20 minutes

**Prerequisites:** Lab 01 complete.

**Tools:** VS Code, Copilot Chat

---

#### Steps

**1. Write the repository-wide instructions**

Copilot reads `.github/copilot-instructions.md` automatically on every request in this repository. Create it:

```bash
mkdir -p $COURSE/.github
code $COURSE/.github/copilot-instructions.md
```

Write rules that are specific and checkable. Vague rules ("write good tests") change nothing; the rules below do:

```markdown
# Copilot Instructions — Automation Engineering

## Test Framework Rules
- Web UI tests use Playwright with TypeScript, never Selenium
- API tests use pytest with the requests library
- Database tests use pytest with direct SQL, no ORM

## File Naming
- Playwright specs: tests/web/<feature>.spec.ts
- pytest API tests: tests/api/test_<feature>.py

## Code Quality
- Never hardcode URLs — read BASE_URL / API_BASE_URL from the environment
- Never use hard waits (sleep, waitForTimeout); use web-first assertions
- Every test must be independent and leave no state behind

## Test Structure
- Test names state the expected behaviour: test_<action>_<condition>_<expected>
- One logical assertion per test
```

**2. Add path-specific instructions**

Files in `.github/instructions/` apply only to paths matching their `applyTo` glob, and combine with the repository-wide file. Create the Python one:

```bash
mkdir -p $COURSE/.github/instructions
code $COURSE/.github/instructions/python-tests.instructions.md
```

Add the following:

```markdown
---
applyTo: "tests/api/**,tests/db/**"
---

# Copilot Instructions — Python Test Files

## Python Style
- PEP 8; maximum line length 120
- Type hints on every function signature
- f-strings only — never % or .format()

## pytest Rules
- Use pytest.raises(ExceptionType), not try/except, for exception tests
- Use pytest.mark.parametrize when the same logic is tested with several inputs
- Fixture scope is function by default; session only for expensive setup
```

Now the TypeScript equivalent:

```bash
code $COURSE/.github/instructions/typescript-tests.instructions.md
```

Add the following:

```markdown
---
applyTo: "tests/web/**"
---

# Copilot Instructions — TypeScript Test Files

## Playwright Rules
- Locators in priority order: getByRole > getByLabel > data-testid > CSS
- Never use XPath or nth-child chains
- Use web-first assertions (await expect(locator).toBeVisible())
- Page Objects live in tests/web/pages/ and expose intent, not selectors
```

**3. Prove the instructions are being applied**

Ask Copilot Chat, with `tests/api/test_health.py` open:

```text
Generate a test that checks the /health endpoint returns 200.
```

The result should read the base URL from the environment and use the naming convention you specified — without you asking for either. Then open a file under `tests/web/` and ask for a UI test: the locator advice should now follow the TypeScript rules instead.

If a rule is ignored, it is almost always too vague. Rewrite it so a reviewer could mark it pass or fail, and try again.

**4. Commit**

```bash
cd $COURSE
git add .github/copilot-instructions.md .github/instructions/
git commit -m "feat: repository and path-specific Copilot instructions"
```

---

#### Validation Checklist

- [ ] `.github/copilot-instructions.md` exists with framework, naming, quality and structure rules
- [ ] Both `.instructions.md` files exist with a correct `applyTo` glob
- [ ] A generated Python test follows the Python rules without being asked
- [ ] A generated Playwright test follows the locator priority order
- [ ] All files committed

#### Lab Summary

Instructions are the cheapest leverage in Copilot: written once, applied to every request, reviewed in a pull request like any other code. They are also the first half of an agent — an agent file is these rules plus an identity and a tool list.

---

### Lab 03 — Build a Reusable Prompt File

**Objective:** Turn a repeatable review task into a versioned prompt file the whole team can run, and confirm it produces consistent output across two different test files.

**Duration:** 35 minutes

**Prerequisites:** Lab 02 complete.

**Tools:** VS Code, Copilot Chat

---

#### Steps

**1. Understand the difference from instructions**

Instructions apply to every request automatically. A prompt file is invoked deliberately for one task — a workflow you want run the same way every time, by everyone. Reviews, triage and data generation are the usual candidates.

**2. Write the review prompt**

```bash
mkdir -p $COURSE/.github/prompts
code $COURSE/.github/prompts/review-tests.prompt.md
```

The file name must end in `.prompt.md`: that is what makes VS Code offer it as the slash command `/review-tests`. Add the following:

```markdown
---
description: Review the open test files for correctness, quality, maintainability and performance
---
# Prompt: Review Automation Tests

Review the currently open test file(s) for:

**Correctness**
- Does each test actually test what its name says?
- Are there assertions that would still pass if the feature were broken?

**Quality**
- Are tests independent — no shared mutable state?
- Do they clean up after themselves?
- Any hardcoded values that belong in environment variables or fixtures?

**Maintainability**
- Could a new joiner tell what the test does from its name and assertions alone?
- Any duplicated pattern that should become a shared fixture?

**Performance**
- Any unnecessary waits or sleeps?

For every issue report: (1) the test name or line, (2) the specific problem,
(3) the corrected code. If a file has no issues in a category, say so explicitly
rather than staying silent.
```

**3. Run it against a file with known problems**

Open `tests/web/legacy-task-list.spec.ts`, an older file kept in the repository on purpose: it has several problems a reviewer should catch. Leave it as it is; this lab only reviews it. In Copilot Chat type `/review-tests` and send it. If the command is not offered, check that the file is in `.github/prompts/` and ends in `.prompt.md`, then reload the window (**Developer: Reload Window**). Check the output against the file yourself: did it find real problems, and did it invent any? An invented finding is a prompt problem, not a Copilot problem — the rubric was not specific enough about evidence.

**4. Run it against a second file and compare**

The value of a prompt file is consistency. Run the same prompt on `tests/api/test_legacy_task_checks.py`, the second older file, and confirm the output has the same four sections in the same order. If the shape drifts, add an explicit output-format section to the prompt and re-run both.

**5. Add a second prompt file of your own**

Write one more prompt file, also named `<task>.prompt.md`, for a task you actually repeat at work — CI failure triage, test data generation, or flaky test analysis. Keep the same discipline: named sections, required output shape, and an instruction about what to do when there is nothing to report.

```bash
cd $COURSE
git add .github/prompts/
git commit -m "feat: reusable prompt files for test review"
```

---

#### Validation Checklist

- [ ] `.github/prompts/review-tests.prompt.md` exists with all four review categories, and `/review-tests` runs it
- [ ] Running it on two different files produced the same section structure
- [ ] At least one real issue was found and one output was checked for invented findings
- [ ] A second prompt file of your own design exists
- [ ] All files committed

#### Lab Summary

A prompt file is a rubric with a name. That is precisely what an agent body is too — so if you can write a good prompt file, you can already write half an agent. The other half is the tool list, which Block B introduces.

---

### Lab 04 — Copilot CLI and Content Exclusions

**Objective:** Drive Copilot from the terminal, and record which files Copilot must never read — the governance step every organisation needs before agents get tool access.

**Duration:** 30 minutes

**Prerequisites:** Lab 03 complete. GitHub CLI authenticated (`gh auth status` is clean).

**Tools:** GitHub CLI 2.50+, Copilot CLI, bash

---

#### Steps

**1. Check the Copilot CLI**

You signed in to both CLIs in Lab 00. Confirm they still work:

```bash
gh auth status          # must show your account
copilot --version       # prints the version; if you get "command not found", raise a red flag
```

The CLI is the same Copilot with a different front end. It matters for this course because on Day 6 you will run an agent headlessly in CI, and the CLI is how that happens.

**2. Use it for terminal work**

Ask it to explain a real failure rather than a toy question. Point the health test at a port where nothing is listening, so it fails the way a test fails when the service is down, and hand the failure to Copilot:

```bash
cd $COURSE
source .venv/Scripts/activate        # macOS/Linux: source .venv/bin/activate
mkdir -p reports
API_BASE_URL=http://localhost:3999 python -m pytest tests/api/test_health.py -q 2>&1 | tail -30 > reports/failure.txt
copilot -p "Read reports/failure.txt and tell me the single most likely root cause of this pytest failure, and the fix" --allow-tool read
```

Note the `-p` flag — a non-interactive prompt that prints and exits. That is the shape a CI job needs. In `-p` mode Copilot cannot stop to ask your permission, so any action that needs approval is refused; `--allow-tool read` grants reading files up front. Keep the prompt on one line and pass the file by name: on Windows, a multi-line prompt such as `"...$(cat file)"` is broken up by the command shim and fails with a parameter error. `reports/` is git-ignored, so `failure.txt` is never committed. A good answer names the connection error and points at `API_BASE_URL` or the API not running.

**3. Review your personal Copilot settings**

Open `https://github.com/settings/copilot` and find **Suggestions matching public code**. If you can change it, set it to **Blocked**: this is the recommended setting for commercial work. If your Copilot seat comes from your organisation, the setting may be locked by its policy; note what it is set to and that your organisation controls it.

**4. Record the content exclusion list**

Content exclusion is configured in GitHub settings (Repository → Settings → Copilot → Content exclusion) and requires a Copilot Business or Enterprise plan. Copilot does **not** read an exclusion file from the repository. What the repository should hold is the team's source-controlled record of what must be excluded, so the setting can be audited and rebuilt:

```bash
code $COURSE/.github/copilot-config.yml
```

Add the following:

```markdown
# Source-controlled record of the content exclusions that must be
# configured in Settings -> Copilot -> Content exclusion.
# This file is documentation. It is not read by Copilot.
exclude:
  - ".env"
  - ".env.*"
  - "**/*secret*"
  - "db/production-seed.sql"
  - "tests/fixtures/auth-tokens.json"
```

> **Note:** Exclusions apply to completions and chat. Per GitHub's documentation they do NOT apply to the Copilot CLI or to agent modes — which is exactly what you use for the rest of this course. Treat exclusion as one control among several, not as a boundary an agent cannot cross.

**5. Write down the governance position**

Add a short section to your instructions file naming what Copilot may and may not be used for in your organisation, and who reviews agent-generated changes. You will grant real tool access starting tomorrow; this is the moment to decide the policy, not after.

```bash
cd $COURSE
git add .github/copilot-config.yml .github/copilot-instructions.md
git commit -m "docs: content exclusion record and Copilot usage policy"
```

---

#### Validation Checklist

- [ ] `copilot --version` works and `gh auth status` is clean
- [ ] A non-interactive `copilot -p` call produced a useful answer about a real failure
- [ ] "Suggestions matching public code" is Blocked, or you have noted your organisation's locked setting
- [ ] `.github/copilot-config.yml` records the exclusion list
- [ ] You can state the limits of content exclusion in one sentence
- [ ] All files committed

#### Lab Summary

You now have both Copilot front ends and a written governance position. Block A is complete: Copilot follows your conventions by default, repeatable tasks are versioned prompts, and you know what the tool is not allowed to see.
