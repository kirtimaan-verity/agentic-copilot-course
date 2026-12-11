# Agentic AI for Automation Engineers with GitHub Copilot
# Lab Guide — Day 5

*Day 5 · 9:00–13:00 · Lab 13 (trainer demo), Lab 15, then Lab 14 · Orchestration and the CI merge gate*

> **How to use this guide**
> Each lab has an objective, prerequisites, numbered steps, a validation checklist
> and a summary. Complete them **in order** — every lab builds on an artefact
> created earlier, and Lab 15 uses the closure agent from Lab 12.
> Blocks marked **PROMPT** are text you type into Copilot Chat. Fenced code blocks are
> either shell commands or the exact contents of a file you are creating — the line
> above each one says which.
> All commands are written for bash. On **Windows 11** run them in **Git Bash**
> (installed with Git for Windows); they work as written, with one difference —
> activating the Python virtual environment is `source .venv/Scripts/activate`
> on Windows instead of `source .venv/bin/activate` (macOS/Linux).
> Abbreviation used throughout: **`$COURSE`** = the course repository on your machine.

| Order today | Lab | Title | Minutes |
|---|---|---|---|
| 1 | **Lab 13** | Orchestrate the Fleet with a Coordinator Agent (trainer demo; repeat it yourself later) | 20 |
| 2 | **Lab 15** | Gate a Pull Request with an Agent in CI | 80 |
| 3 | **Lab 14** | Write the Framework-Free Orchestrator (finish at home if needed) | 60 |

Do **Lab 15 before Lab 14**: it needs GitHub and is easier with the trainer in the room. Lab 14 runs entirely on your machine.

## Start of Day 5: get today's updates (2 minutes)

Today's files include the two starters for Labs 14 and 15. Pull them into your copy:

```bash
cd $COURSE
git checkout main
git pull --no-rebase --no-edit https://github.com/kirtimaan-verity/agentic-copilot-course.git main
git push origin main
ls starters/          # expect: lab14  lab15
```

During the Lab 13 demo, create `docs/orchestration-notes.md` and write three observations: what held, what slipped, and which failure you would refuse to accept in production. Lab 14 starts from them.

---

### Lab 13 — Orchestrate the Fleet with a Coordinator Agent

**Objective:** Build an agent whose only job is delegation: it runs the other agents in order, keeps a state file, and pauses for approval between phases. Then abandon a run mid-flight and resume it — and find where the approach leaks.

**Duration:** 20 minutes · **trainer demonstration** on Day 5. Watch it on the screen and note what holds and what slips: you need those notes for Lab 14. The steps below let you repeat it yourself afterwards.

**Prerequisites:** Lab 12 complete. All previous agents present in `.github/agents/`.

**Tools:** VS Code, Copilot Chat (agent mode with subagents)

---

#### Steps

**1. Write the orchestrator**

```bash
code $COURSE/.github/agents/stlc-orchestrator.agent.md
```

Add the following:

```markdown
---
name: stlc-orchestrator
description: Coordinates the test pipeline by delegating to the role agents in order, with a state file and approval gates.
tools: ['search', 'read', 'edit', 'agent']
---
You coordinate a test pipeline. You do no testing work yourself — you delegate.

Phases, strictly in this order:
1. analyse -> delegate to requirements-analyst
2. plan    -> delegate to test-planner
3. design  -> delegate to test-designer
4. close   -> delegate to closure-agent

State protocol:
- Before anything, read pipeline_state.json (create it if absent, every phase "pending").
- Skip any phase already marked "done".
- Set a phase "running" before delegating and "done" with a one-line result after.
- After EVERY phase, stop and ask: "Phase <name> done — approve continuing to
  <next>?" Do not continue without an explicit yes.

If a subagent fails or returns something unusable, record "failed" with the
reason and stop.
```

> **Note:** The name of the subagent tool varies between VS Code builds. Open the agent picker and copy the exact name your build lists into `tools:`. This is the most version-sensitive line in the course — check it before you run.

**2. Run the pipeline**

Reload, select **stlc-orchestrator**:

```text
Run the pipeline for epic CAC-101.
```

Expected: `pipeline_state.json` is created, each phase is delegated in turn with the subagent's work visible, and it pauses for your approval after every phase. Approve each and let it reach the closure verdict.

**3. Abandon and resume**

Reset the state file to all-pending and start again. Approve phases 1 and 2, then **close the chat session** — simulating the realistic failure: someone walks away mid-run. Open a new chat with **stlc-orchestrator**:

```text
Resume the pipeline for epic CAC-101.
```

Expected: it reads the state file, reports phases 1–2 done, and continues from phase 3 without repeating them.

**4. Probe the limits — the actual point of this lab**

Run the resume test twice more and watch for any of these:

- a completed phase re-run despite the state file — skipping is convention here, not enforcement
- a phase started without asking for approval — prompt discipline slipping
- phases attempted out of order

Record three observations in `docs/orchestration-notes.md`: what held, what slipped, and which failure you would refuse to accept in production. These are not bugs to apologise for — they are the requirements list for Lab 14.

```bash
cd $COURSE
git add .github/agents/stlc-orchestrator.agent.md pipeline_state.json docs/orchestration-notes.md
git commit -m "feat: declarative STLC orchestrator with state file and approval gates"
```

---

#### Validation Checklist

- [ ] `stlc-orchestrator.agent.md` delegates in the fixed phase order
- [ ] `pipeline_state.json` created and updated through the run
- [ ] Approval was requested after every phase
- [ ] Resume after abandonment skipped the completed phases
- [ ] `docs/orchestration-notes.md` records at least one observed reliability gap
- [ ] Committed

#### Lab Summary

One agent coordinating four gets a working pipeline in zero lines of code — and its guarantees are exactly as strong as prompt discipline, which you just measured. That measurement is the argument for the next lab.

---

### Lab 15 — Gate a Pull Request with an Agent in CI

**Objective:** Make the closure agent's verdict a merge gate. The agent runs on your machine and you commit its verdict to the pull request. CI checks that the verdict is fresh and agrees with CI's own test run, waits for a human approval, and blocks the merge unless the verdict is GO.

**Duration:** 80 minutes

**Prerequisites:** Lab 12 complete: `closure-agent.agent.md` committed and pushed to your fork. Copilot CLI signed in (Lab 00). `gh` signed in with the `workflow` scope (step 1 adds it). Actions enabled on your fork (Lab 00). Your fork is public, so branch protection is available. The starter workflow is in your repository at `starters/lab15/agent-gate.yml`. A Slack webhook is optional.

**Tools:** GitHub Actions, Copilot CLI (on your machine), gh

> **Why the agent runs on your machine.** An agent step inside GitHub Actions needs a credential that carries a Copilot entitlement, stored as a repository secret. Whether that is allowed is your organisation's decision, not a line of YAML. This lab therefore splits the run: the agent step is attended, on your machine, and everything after it is unattended in CI. Your trainer demonstrates the fully unattended version in the debrief, and the starter contains it as a commented-out block for the stretch task.

---

#### How the gate works

| Where | What happens |
|---|---|
| Your machine | You regenerate the reports, the closure agent writes `gate/gate-summary.md` ending with one line `VERDICT=GO`, `VERDICT=CONDITIONAL` or `VERDICT=NO-GO`, and you commit that file **last** |
| CI — `test` job | CI runs the test suite itself and uploads its own `reports/` |
| CI — `closure` job | **Freshness:** fails if any file outside `gate/` changed after the verdict commit. **Evidence:** fails if CI's run has failing tests while the verdict says GO. **Approval:** waits for a `release-gate` reviewer. **Gate:** passes only if the last line is exactly `VERDICT=GO` |
| GitHub | Branch protection requires the `closure` check, so a failed check blocks the merge |

The freshness and evidence checks are what make a committed verdict trustworthy: you cannot gate today's code with yesterday's verdict, and you cannot type GO over a failing suite.

---

#### Steps

**1. Add the starter workflow and the approval environment**

```bash
cd $COURSE
mkdir -p .github/workflows
gh auth refresh -s workflow          # once: lets you push workflow files; approve in the browser
cp starters/lab15/agent-gate.yml .github/workflows/agent-gate.yml
gh api repos/{owner}/{repo}/environments/release-gate -X PUT
```

Then in the GitHub UI: **Settings → Environments → release-gate → Required reviewers**, add yourself and save. Or from the terminal:

```bash
gh api repos/{owner}/{repo}/environments/release-gate -X PUT --input - <<EOF
{ "reviewers": [ { "type": "User", "id": $(gh api user -q .id) } ] }
EOF
```
 This environment is the human-in-the-loop control, enforced by the platform rather than by prompt wording.

Read the starter top to bottom before you change anything. It already contains:

- the trigger `pull_request` (opened, synchronize)
- the complete `test` job — runs pytest with `--json-report` and c8 into `reports/` (test failures do not stop the job: they are evidence), uploads `reports/`, `timeout-minutes: 15`
- the first half of the `closure` job — `needs: test`, `timeout-minutes: 5`, checkout of the pull request head with full history, download of CI's `reports/`, and the **freshness** and **evidence** checks
- the complete `notify` job — posts the summary to Slack via `SLACK_WEBHOOK_URL`, or prints it to the job log if the secret is empty
- a commented-out **in-CI agent** block (stretch task only)

**2. Complete the closure job**

Find the TODO markers in the `closure` job and add three things:

```yaml
  closure:
    needs: test
    runs-on: ubuntu-latest
    environment: release-gate          # TODO 1: a person approves every run
    timeout-minutes: 5
    steps:
      # ... starter steps: checkout, download reports, freshness, evidence ...
      - uses: actions/upload-artifact@v4   # TODO 2: notify downloads this by name
        with:
          name: gate-summary
          path: gate/gate-summary.md
      - name: Gate on the verdict line     # TODO 3: only the exact line passes
        run: |
          cat gate/gate-summary.md
          tail -n 1 gate/gate-summary.md | tr -d '\r' | grep -qx 'VERDICT=GO'
```

`tr -d '\r'` makes the check safe for Windows line endings, and `grep -qx` matches the whole line only, so `VERDICT=CONDITIONAL` and `VERDICT=NO-GO` both fail the job. Whether a CONDITIONAL verdict should ever merge is a team policy decision — and this line is where that policy is written down.

Read the YAML line by line before committing. CI is exactly where silent drift hurts most. Confirm the `needs:` edges, that the environment is on the `closure` job, that every job has a timeout, and that the `closure` job has no `name:` line (the required-check name must be exactly `closure`).

**3. Bound the blast radius, push, and require the check**

There is no per-run spend cap for the Copilot CLI. Add a header comment to the top of `agent-gate.yml` naming what does bound this gate, for example:

```yaml
# Bounds of this gate:
# - The closure agent runs on a developer machine with --allow-tool read only.
# - CI verifies the verdict is fresh and agrees with CI's own test results.
# - Every closure run needs a release-gate reviewer; every job has timeout-minutes.
# - Model use is governed by the organisation's Copilot policy.
```

It is a new file, so `git commit -a` will not pick it up:

```bash
git add .github/workflows/agent-gate.yml
git commit -m "ci: agent merge gate"
git push origin main
```

Protect `main` and require the `closure` check — via **Settings → Branches**, or:

```bash
gh api repos/{owner}/{repo}/branches/main/protection -X PUT --input - <<'EOF'
{
  "required_status_checks": { "strict": true, "contexts": ["closure"] },
  "enforce_admins": true,
  "required_pull_request_reviews": { "required_approving_review_count": 0 },
  "restrictions": null
}
EOF
```

`enforce_admins` is `true` because you own this repository: without it, an owner can merge past a failing gate, and the block in step 4 would not hold. If `closure` is not offered in the UI list yet, that is normal until the workflow has run once.

**4. Red run — a failing test, a NO-GO verdict, a blocked merge**

```bash
git checkout -b gate-test
# re-break the same API test you broke in Lab 12, then commit the code change:
git commit -am "test: deliberately failing test to exercise the gate"

# fresh evidence, exactly as in Lab 12 (the API must be running: node api/server.js &)
python -m pytest tests/ --json-report --json-report-file=reports/pytest-report.json -q
npx c8 --reporter=json-summary --report-dir=reports/coverage npm test --silent 2>/dev/null || true

# the closure agent writes the verdict
mkdir -p gate
copilot -p "Evaluate reports/ against your exit criteria and print the verdict block. End with one final line: VERDICT=GO, VERDICT=CONDITIONAL or VERDICT=NO-GO" \
  --agent closure-agent --allow-tool read --trust-folder | sed '/^VERDICT=/q' > gate/gate-summary.md
tail -n 1 gate/gate-summary.md      # expect: VERDICT=NO-GO

# commit the verdict LAST
git add gate/gate-summary.md
git commit -m "gate: closure verdict"
git push -u origin gate-test
gh pr create --fill
```

The flags matter: `--allow-tool read` lets the agent read files without asking (a `-p` run cannot ask, so anything not allowed is refused), and `--trust-folder` trusts this repository for this one run so its custom agents load. `sed '/^VERDICT=/q'` keeps everything up to and including the verdict line and drops what follows, such as usage statistics, which would otherwise end the file and fail the gate. Keep the prompt on one line, as here: the `\` only continues the command.

Watch the whole oversight story on one screen: `test` completes → `closure` **waits for your environment approval** → you approve → the freshness and evidence checks pass → the gate fails on `VERDICT=NO-GO` → branch protection blocks the merge → the summary lands in Slack or the job log.

Open the `gate-summary` artifact and confirm the verdict names the failing test as the blocking criterion.

**5. Green run — fix, re-judge, merge**

```bash
# restore the test, then:
git commit -am "fix: restore the test"
python -m pytest tests/ --json-report --json-report-file=reports/pytest-report.json -q
npx c8 --reporter=json-summary --report-dir=reports/coverage npm test --silent 2>/dev/null || true
copilot -p "Evaluate reports/ against your exit criteria and print the verdict block. End with one final line: VERDICT=GO, VERDICT=CONDITIONAL or VERDICT=NO-GO" \
  --agent closure-agent --allow-tool read --trust-folder | sed '/^VERDICT=/q' > gate/gate-summary.md
tail -n 1 gate/gate-summary.md      # expect: VERDICT=GO
git add gate/gate-summary.md && git commit -m "gate: closure verdict" && git push
# approve release-gate on the run; expect: closure passes -> merge unblocked
gh pr merge --squash --delete-branch
```

Note what just happened: the agent file you wrote in a chat window produced the verdict that gated a real merge, unchanged — and CI verified the claim before enforcing it.

---

#### Stretch (fast finishers)

- **Try to cheat.** On a new branch, break a test but set the last line of `gate/gate-summary.md` to `VERDICT=GO` by hand, commit, push and open a PR. The evidence check must fail the job. Then change a source file *after* a genuine GO verdict: the freshness check must fail.
- **Fully unattended.** Only if your organisation allows a fine-grained personal access token with the Copilot Requests permission and you may add repository secrets: store the token as a secret, uncomment the in-CI agent block in the starter, and remove the committed verdict from the flow. Note which of the five unattended-run questions (trigger, credentials, run limit, approval, run record) this needed.
- **Notify.** Add a Slack webhook as `SLACK_WEBHOOK_URL` and see the summary posted.

---

#### Validation Checklist

- [ ] `agent-gate.yml` has `test` → `closure` → `notify` with `needs:` edges, timeouts on every job, and `closure` on the `release-gate` environment
- [ ] `gate/gate-summary.md` was written by `closure-agent.agent.md` and ends with a `VERDICT=` line
- [ ] The verdict was the last commit, so the freshness check passed
- [ ] The NO-GO run failed the `closure` check and branch protection blocked the merge
- [ ] The GO run passed after your approval and the PR merged
- [ ] A header comment in the workflow names the bounds of the gate

#### Troubleshooting

| Symptom | Fix |
|---|---|
| `closure` never asks for approval | `environment: release-gate` missing, or no required reviewer set |
| Freshness check fails: code changed after the verdict | Re-run the agent and commit `gate/gate-summary.md` last, then push |
| Evidence check fails on a GO verdict | You ran the agent on old reports — regenerate `reports/` first |
| Gate fails although the summary says GO | The last line is not exactly `VERDICT=GO` — re-run with the full prompt, no text after that line |
| `closure` not offered as a required check | Let the workflow run once; keep the job id `closure` with no `name:` |
| `copilot: agent not found` | Run from the repository root; `closure-agent.agent.md` must be in `.github/agents/` |
| `copilot` reports an unknown option | Run `copilot --help` and check the spelling of `--allow-tool` and `--trust-folder` on your version; if `--trust-folder` is missing, drop it and answer the trust prompt once by running `copilot` interactively in the repository |
| `gate/gate-summary.md` is empty | `sed` found no line starting `VERDICT=`: run the `copilot` command without `\| sed ...` to see the answer, and tighten the prompt |
| Pushing the workflow is refused | Run `gh auth refresh -s workflow`, then push again |
| No workflow run appears on the pull request | Open the **Actions** tab of your fork and enable workflows, then push again |
| `gh api .../environments` or `.../protection` returns 404 | `gh` is pointing at the trainer's repository: `gh repo set-default <your-username>/agentic-copilot-course` |

#### Lab Summary

CI is the production orchestrator: `needs:` gives deterministic edges, environments give real human approval, branch protection is the enforcement, and the audit trail comes free. The agent's verdict is evidence in the pull request; CI verifies it is fresh and consistent with its own test run before enforcing it. Running the agent itself inside CI adds one thing — a Copilot credential in CI — which is a policy decision for your organisation, not a YAML change.

---

### Lab 14 — Write the Framework-Free Orchestrator

**Objective:** Complete `pipeline.py` from a starter skeleton so that step order, skip-on-resume, retry with backoff, parallel design and data, and the closure approval gate are enforced by code rather than convention — then kill it mid-run and prove the difference.

**Duration:** 45 minutes

**Prerequisites:** Lab 15 complete (do Lab 15 first on Day 5; finish Lab 14 afterwards or at home). `docs/orchestration-notes.md` with three observations from the Lab 13 demo: what held, what slipped, and which failure you would refuse in production. The starter skeleton is in your repository at `starters/lab14/pipeline.py`.

**Tools:** VS Code, Copilot Chat, Python 3.11+, the `mcp` Python SDK

> **Why a skeleton.** The plumbing — connecting to an MCP server over stdio, calling one tool, writing the state file — is not what this lab teaches, so it is already written. You write the control flow: the part that turns the reliability gaps you recorded in Lab 13 into guarantees.

---

#### What the skeleton already contains

| Part | What it does |
|---|---|
| Constants | Paths resolved from the repository root: `pipeline_state.json`, the output folder `docs/pipeline/`, and the two servers `tools/mcp-jira-mock/server.js` and `tools/mcp-local/server.js` (started with `node`) |
| `call_tool(server, tool, args)` | Opens a stdio session to one MCP server, calls one tool, returns the text |
| Five step functions | `analyse` (`get_epic`, `get_acceptance_criteria` for CAC-101), `plan` (`get_backlog`, `get_git_churn`), `design` (`list_test_files`), `data` (`search_confluence`), `close` (reads `reports/pytest-report.json`, writes the pass rate). Each writes a markdown file under `docs/pipeline/`. `design` and `data` pause briefly so you can see them interleave and have time to press Ctrl+C |
| `STEPS` | The ordered list of the five names and functions |
| State helpers | `load_state()` (creates the file with every step `pending` if absent), `save_state()`, `mark(state, step, status)` (sets `pending` / `running` / `done` / `failed` with a timestamp and saves immediately), `print_status()` |
| CLI | `run` (resets every step to `pending`), `resume` (keeps the state), `status` (works out of the box) |

And five `# TODO` markers — the part you write:

1. **The step loop** — run `STEPS` in order and **skip** any step already `done`. A step left `running` by a kill must re-run, never be skipped.
2. **`run_step`** — up to 3 attempts with exponential backoff (1s, 2s, 4s) on exception; then mark `failed` and exit non-zero.
3. **Parallelism** — `design` and `data` run concurrently via `asyncio.gather`; both must succeed before `close`.
4. **The human gate** — before `close`, `input("approve closure phase? [y/N] ")`; abort cleanly unless `y`.
5. **`run_pipeline(resume)`** — the entry point that ties the four together.

---

#### Steps

**1. Set up and prove the plumbing**

```bash
cd $COURSE
source .venv/bin/activate          # Windows Git Bash: source .venv/Scripts/activate
pip install mcp
mkdir -p tools/pipeline
cp starters/lab14/pipeline.py tools/pipeline/pipeline.py
cd tools/pipeline
python pipeline.py status
```

Expected: the state is printed, with every step `pending`. If `status` works, the skeleton works — everything after this is orchestration. Now find every `# TODO` in the file.

**2. Complete only the TODOs, against your own observed gaps**

Open `docs/orchestration-notes.md` as context first — you are asking for fixes to problems you personally observed in Lab 13. Then ask Copilot Chat:

```text
Complete only the TODOs in tools/pipeline/pipeline.py and keep the existing helpers, constants, step functions and CLI unchanged. Standard library plus the mcp SDK only. These requirements fix the reliability gaps in docs/orchestration-notes.md:

1. Step loop: run STEPS in order. A step whose state is "done" is SKIPPED — enforced in code, not by convention. A step left "running" by an interrupted run is re-run.
2. run_step: up to 3 attempts with exponential backoff (1s, 2s, 4s) on exception, using mark() before and after each attempt; then mark "failed" and exit non-zero.
3. Parallelism: design and data run concurrently via asyncio.gather; both must succeed before close.
4. Human gate: before close, input("approve closure phase? [y/N] ") and abort cleanly unless y.
5. run_pipeline(resume): ties 1–4 together; "run" starts fresh, "resume" keeps the state file.

Keep it readable. This file is teaching material. No classes.
```

If Copilot rewrites the skeleton's helpers instead of filling the TODOs, undo and ask again, more narrowly.

Now read every line it wrote. If you cannot explain a line, delete it or ask what it does — an orchestrator you do not understand is worse than no orchestrator. You write about 40 lines; the finished file is about 150 lines of code plus comments.

**3. Run it**

```bash
python pipeline.py run
```

Expected: steps in order, the state file updating after each transition, `design` and `data` visibly interleaving in the log, and the closure gate waiting for your `y`.

**4. Kill and resume — now with a guarantee**

```bash
python pipeline.py run      # press Ctrl+C during the design step
python pipeline.py status
python pipeline.py resume
```

Expected: `status` shows `analyse` and `plan` done, and `resume` skips them **every time**. Repeat the kill and resume twice to convince yourself it is deterministic. That determinism is the entire difference between this lab and the last one.

**5. Force the retry path, then commit**

Rename one MCP server script temporarily (for example `tools/mcp-local/server.js` → `server.js.bak`) and `resume`. Expected: three attempts at 1s, 2s and 4s in the log, then `failed` and a non-zero exit:

```bash
python pipeline.py resume; echo "exit code: $?"     # expect a non-zero exit code
```

Restore the server, resume to completion, and commit:

```bash
cd $COURSE
git add tools/pipeline/ docs/pipeline/ docs/orchestration-notes.md pipeline_state.json
git commit -m "feat: framework-free pipeline.py with checkpoint/resume, retries and HITL"
```

---

#### Stretch (fast finishers)

- Add a run record to the state file: start and end time, and the git commit of `.github/agents/` at the time of the run.
- Kill a run while a step is `running` and confirm `resume` re-runs that step rather than skipping it.
- Explain who reads the non-zero exit code from step 5 — a shell script, a scheduler, a CI job — and what each would do with it. You will meet the CI case in Lab 15.

---

#### Validation Checklist

- [ ] `python pipeline.py status` worked on the untouched skeleton
- [ ] You wrote about 40 lines, stdlib plus `mcp` only, the skeleton's helpers are unchanged, and you can explain every line
- [ ] Steps run in order; design and data run concurrently via `asyncio.gather`
- [ ] Ctrl+C plus `resume` deterministically skips completed steps — tested twice
- [ ] A broken server produced three backoff retries, then `failed` with a non-zero exit
- [ ] The `input()` gate blocks closure until approved
- [ ] Committed

#### Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'mcp'` | Activate `.venv` first, then `pip install mcp` |
| A step hangs connecting to a server | Check the server path in the skeleton's constants; run `node server.js` on its own to see its error |
| `resume` re-runs `analyse` and `plan` | The loop must check `status == "done"` before calling each step |
| `design` and `data` run one after the other | They are being awaited separately — await them together inside `asyncio.gather` |
| Copilot rewrote the helpers or the CLI | Undo, and re-prompt with "complete only the TODOs" |

#### Lab Summary

The same MCP servers now serve two different clients — Copilot agents and your own Python — which is MCP's portability promise made concrete. And order, resume, retry, human approval and fan-out fit in about a hundred and fifty readable lines: frameworks package these guarantees, they do not invent them. Adopt one when state must outlive the process or topologies branch.
