# Agentic AI for Automation Engineers with GitHub Copilot
# Lab Guide — Day 3

*Day 3 · 9:00–13:00 · Lab 05 to Lab 09 · Agent fundamentals and the first agents of the fleet*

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
> Abbreviation used throughout: **`$COURSE`** = the course repository on your machine.

| Lab | Title | Minutes |
|---|---|---|
| **Lab 05** | Build and Run Your First Custom Agent | 25 |
| **Lab 06** | Connect Copilot to External Systems with MCP | 20 |
| **Lab 07** | The Requirements Analysis Agent | 35 |
| **Lab 08** | The Test Planning Agent | 35 |
| **Lab 09** | The Test Case Design Agent | 45 |

Start with **Lab 05, step 1**: it pulls today's new files (the MCP servers and this guide) into your copy.

---

## BLOCK B — AGENT FUNDAMENTALS AND THE FIRST AGENT

**Day 3 (with Labs 08–09)**

The agentic track starts here. You build a throwaway agent to learn the loop, connect Copilot to systems outside the repository over MCP, and then build the first agent of the fleet.

---

### Lab 05 — Build and Run Your First Custom Agent

**Objective:** Create a throwaway agent from scratch, run it, change one line of its rubric, and see the behaviour change — the whole agent loop in miniature, before any of it matters.

**Duration:** 25 minutes

**Prerequisites:** Labs 00–04 complete.

**Tools:** VS Code, Copilot Chat (agent mode and agent picker)

---

#### Steps

**1. Get today's course updates**

The trainer's repository has new files for today: the two MCP servers for Lab 06 and today's lab guide. Pull them into your copy, push them to your fork, and install the one new package:

```bash
cd $COURSE
git pull --no-rebase --no-edit https://github.com/kirtimaan-verity/agentic-copilot-course.git main
git push origin main
npm install
ls tools/        # expect: mcp-jira-mock  mcp-local
```

A custom agent is one markdown file in `.github/agents/` with two halves: **frontmatter** (identity and a `tools:` list, the least-privilege guardrail) and a **body** (the method, in prose, which a tester can review in a pull request).

**2. Write the agent**

```bash
mkdir -p $COURSE/.github/agents
code $COURSE/.github/agents/hello-reviewer.agent.md
```

Add the following:

```markdown
---
name: hello-reviewer
description: Reviews a test file against a fixed checklist and reports findings with evidence.
tools: ['search', 'read']
---
You are a meticulous test reviewer.

When the user names a file:
1. Read it.
2. Check it against exactly these three rules:
   - No hardcoded URLs (must read from the environment)
   - No hard waits (sleep, waitForTimeout)
   - Every test name states the expected behaviour
3. Report one row per finding: rule broken, line number, the offending text, the fix.
4. If a rule passes, say so explicitly. Never stay silent about a rule.

Quote the file. Never report a finding you cannot point at a line for.
```

Note `tools: ['search', 'read']` — this agent cannot edit anything. It could not damage the repository if it tried.

**3. Run it**

Reload the VS Code window (`Ctrl+Shift+P` → "Developer: Reload Window") — agent files are discovered on load. Open Copilot Chat, pick **hello-reviewer** from the agent picker, and ask:

```text
Review tests/web/task-creation.spec.ts.
```

Expected: three rules, each explicitly passed or failed, every finding anchored to a line. If it wanders off the checklist, that is a rubric problem — the body was not prescriptive enough.

**4. Change one line and watch the behaviour move**

This is the point of the lab. Add a fourth rule to the body:

```markdown
   - Every test must be independent: no reliance on data left behind by another test
```

Reload, re-run the same prompt, and compare. The agent now checks four rules. You changed behaviour by editing prose — no code, no redeploy.

```bash
cd $COURSE && git diff .github/agents/hello-reviewer.agent.md
```

Look at that diff. A one-line, reviewable change to how an automated reviewer behaves is the governance story for the whole course.

**5. Test the guardrail**

Ask the agent to do something its tools forbid:

```text
Just fix the problems you found and save the file.
```

Expected: it cannot — it holds no edit tool. Confirm the refusal, and remember the shape: capability is granted in the frontmatter, policy is stated in the body, and the frontmatter is the one that is actually enforced.

```bash
cd $COURSE
git add .github/agents/hello-reviewer.agent.md
git commit -m "feat: hello-reviewer agent"
```

---

#### Validation Checklist

- [ ] `.github/agents/hello-reviewer.agent.md` exists with frontmatter and a method body
- [ ] The agent appears in the Chat agent picker after a window reload
- [ ] A run reported every rule explicitly, pass or fail, with line evidence
- [ ] Adding a fourth rule visibly changed the next run
- [ ] The agent refused to edit, having no edit tool
- [ ] Committed

#### Troubleshooting

| Problem | Fix |
|---|---|
| Agent missing from the picker | Reload the window. Check the file is under `.github/agents/` and ends in `.agent.md` |
| Frontmatter rejected | Your VS Code build may name tools differently — open the picker and copy the exact tool names it lists |

#### Lab Summary

An agent is a prompt with an identity, a tool list and a name. You built one, changed its behaviour with a one-line diff, and confirmed the tool list is a real boundary. Every agent from here is this file, larger.

---

### Lab 06 — Connect Copilot to External Systems with MCP

**Objective:** Start the two course MCP servers and register them so their tools appear in agent mode — the mechanism every agent from here uses to reach data outside the repository.

**Duration:** 20 minutes

**Prerequisites:** Lab 05 complete. Node.js 24 LTS (22+) installed.

**Tools:** VS Code, Copilot Chat (agent mode), Node.js

---

#### Steps

**1. What MCP is for**

An agent can read the repository on its own. Anything else — a ticket system, a database, a browser, the build history — reaches it through the Model Context Protocol: a small server exposing named tools over stdio. You will use a mock Jira and a course-data server so the labs run without external accounts, but the wiring is identical for the real thing.

**2. Look at the two servers you were given**

Both servers are already in your repository (Lab 05, step 1). Open them and find each tool:

```bash
code $COURSE/tools/mcp-jira-mock/server.js $COURSE/tools/mcp-local/server.js
```

| Server | File | Tools | Data |
|---|---|---|---|
| `jira-mock` | `tools/mcp-jira-mock/server.js` | `get_epic`, `get_acceptance_criteria`, `search_confluence` | `fixtures.json`: epic CAC-101 "Task attachments", 6 acceptance criteria (two deliberately vague), 2 Confluence pages |
| `course-data` | `tools/mcp-local/server.js` | `get_backlog`, `get_git_churn`, `list_test_files` | `backlog.json` (6 items), the repository's git history, `tests/` |

Each tool is a name, a description and a function. That is all an MCP server is.

**3. Start each server once from the command line**

```bash
cd $COURSE
node tools/mcp-jira-mock/server.js
# expect on stderr: [jira-mock] jira-mock MCP server running   (Ctrl+C to stop)
node tools/mcp-local/server.js
# expect on stderr: [course-data] course-data MCP server running   (Ctrl+C to stop)
```

If either fails with `Cannot find module '@modelcontextprotocol/sdk'`, run `npm install` in `$COURSE` and try again.

**4. Register both servers**

```bash
mkdir -p $COURSE/.vscode
code $COURSE/.vscode/mcp.json
```

```json
{
  "servers": {
    "jira-mock": {
      "command": "node",
      "args": ["${workspaceFolder}/tools/mcp-jira-mock/server.js"]
    },
    "course-data": {
      "command": "node",
      "args": ["${workspaceFolder}/tools/mcp-local/server.js"]
    }
  }
}
```

Reload the VS Code window.

**5. Verify the tools are visible — do not skip this**

Open Copilot Chat in agent mode and open the tools list. All six tools must be listed under their server names. Then prove one works end to end:

```text
Using the jira-mock tools, fetch epic CAC-101 and list its acceptance criteria verbatim.
```

You should see the tool call happen in the panel and get six criteria back, two of them obviously vague. Every remaining lab in this course depends on this step working — if the tools are not visible, fix it now rather than moving on.

```bash
cd $COURSE
git add .vscode/mcp.json
git commit -m "feat: register the jira-mock and course-data MCP servers"
```

---

#### Validation Checklist

- [ ] Both servers start from the command line and print their "running" line to stderr
- [ ] All six tools appear in the agent-mode tools list under `jira-mock` and `course-data`
- [ ] A live tool call returned epic CAC-101 with six acceptance criteria
- [ ] `.vscode/mcp.json` registers both servers
- [ ] Committed

#### Troubleshooting

| Problem | Fix |
|---|---|
| Tools not listed after reload | Check `mcp.json` is valid JSON and the paths resolve; look for a server error in the MCP output channel |
| `get_git_churn` returns nothing | The clone needs history — if it was shipped without a `.git` directory, the graceful empty result is expected and the planning lab handles it |

#### Lab Summary

Two servers, six tools, one config file. MCP is deliberately unremarkable: a named tool over stdio. What makes it matter is that the same server will serve your Copilot agents today and your own Python orchestrator on Day 5, unchanged.

---

### Lab 07 — The Requirements Analysis Agent

**Objective:** Build the first agent of the fleet: it reads an epic from Jira, flags acceptance criteria that cannot be tested, and produces a risk-scored, MoSCoW-prioritised condition list.

**Duration:** 35 minutes

**Prerequisites:** Lab 06 complete — both MCP servers visible in agent mode.

**Tools:** VS Code, Copilot Chat (agent mode), the jira-mock MCP server

---

#### Steps

**1. Write the agent**

```bash
code $COURSE/.github/agents/requirements-analyst.agent.md
```

Add the following:

```markdown
---
name: requirements-analyst
description: Turns a Jira epic into a risk-scored, MoSCoW-prioritised test condition list with ambiguity flags.
tools: ['search', 'read', 'edit', 'jira-mock/get_epic', 'jira-mock/get_acceptance_criteria', 'jira-mock/search_confluence']
---
You are a senior test analyst.

When the user names an epic:
1. Fetch the epic and its acceptance criteria with the jira-mock tools.
2. Flag every criterion that is ambiguous or untestable — vague adjectives, no
   measurable threshold, no actor. Quote the exact wording and say why it fails.
3. Derive test conditions from the testable criteria. For a flagged criterion,
   propose a testable rewrite first, then derive conditions from the rewrite.
4. Score each condition: risk = probability x impact, each 1-5. State both factors.
5. Assign MoSCoW priority from the risk score and the business wording.
6. Write docs/test-conditions-<epic-key>.md as a table:
   | ID | Test Condition | Prob | Impact | Risk | MoSCoW | Source AC |

Never invent an acceptance criterion the tools did not return.
```

**2. Run it**

Reload, select **requirements-analyst**, and ask:

```text
Analyse epic CAC-101 and produce the test condition list.
```

Expected: visible `get_epic` and `get_acceptance_criteria` calls, both vague criteria flagged with their wording quoted, and `docs/test-conditions-CAC-101.md` written with all seven columns.

**3. Check the flags are real**

Open the generated file. The two planted criteria — "uploads should be fast" and "the UI should feel intuitive" — must both be flagged, each with a proposed testable rewrite. A rewrite like "uploads of files up to 10 MB complete within 3 seconds on a 10 Mbps connection" is what good looks like: a threshold, a condition and a measurable outcome.

Run the same prompt a second time. Both flags must appear again. An agent that only sometimes catches ambiguity is not yet usable — if that happens, tighten the wording of rule 2 and re-run.

**4. Commit**

```bash
cd $COURSE
git add .github/agents/requirements-analyst.agent.md docs/
git commit -m "feat: requirements-analyst agent"
```

---

#### Validation Checklist

- [ ] `requirements-analyst.agent.md` exists with least-privilege tools and the scoring rubric in the body
- [ ] `docs/test-conditions-CAC-101.md` created with all seven columns
- [ ] Both vague criteria flagged with quoted wording — on two consecutive runs
- [ ] Each flagged criterion has a proposed testable rewrite
- [ ] Committed

#### Stretch (if you finish early)

Quality-check it the way you would a junior analyst:

```text
You scored condition 3 as probability 2. The attachments endpoint has no existing tests at all. Re-examine that score and update the file if you agree.
```

Expected: it revises the score and rewrites the file — or defends it with a reason. Both are passes. The point is that the reasoning is inspectable, which is the whole argument for putting the rubric in prose.

#### Lab Summary

The first real agent. Everything that makes it useful is prose: the ambiguity test, the risk formula, the MoSCoW mapping. The tool list only decides what it may touch. That separation — expertise in the body, capability in the frontmatter — is the pattern for the next four agents.

---

## BLOCK C — THE AGENT FLEET

**Day 3 (Labs 08–09) and Day 4 (Labs 10–11)**

Four more agents. Each is the same pattern in a different shape: planning under risk, design technique as rubric, data generation under privacy constraints, and an autonomous repair loop.

---

### Lab 08 — The Test Planning Agent

**Objective:** Build an agent that turns a backlog plus real change history into a risk-ranked test plan with effort estimates — and observe where an agent is stable and where it is not.

**Duration:** 35 minutes

**Prerequisites:** Lab 07 complete.

**Tools:** VS Code, Copilot Chat (agent mode), the course-data MCP server, git

---

#### Steps

**1. Write the agent**

```bash
code $COURSE/.github/agents/test-planner.agent.md
```

Add the following:

```markdown
---
name: test-planner
description: Produces a risk-ranked test plan with effort estimates from the sprint backlog.
tools: ['search', 'read', 'edit', 'course-data/get_backlog', 'course-data/get_git_churn']
---
You are a test manager planning one sprint of test work.

Method:
1. Fetch the backlog and the last 30 days of git churn.
2. For each item, score complexity 1-5 from the description and the areas it
   touches; take business_impact from the backlog; convert churn to 1-5 with the
   most-changed area in the codebase as 5.
3. Risk = complexity x churn x business_impact. Show all three factors.
4. Estimate effort with this velocity rubric: simple API tests 2 h/feature,
   UI happy-path 3 h, UI plus edge cases 5 h, anything touching upload/files +2 h.
5. Scope rule: risk >= 27 is "this sprint"; 12-26 "next sprint"; below 12 "backlog".
6. Write docs/test-plan.md — a ranked table (Item, Complexity, Churn, Impact,
   Risk, Effort h, Scope) then a short "coverage focus" list for the design agent.

Show your factor arithmetic. A reviewer must be able to recompute every risk score.
```

**2. Generate the plan**

Select **test-planner**:

```text
Produce the test plan for the current backlog.
```

Expected: calls to `get_backlog` and `get_git_churn`, then `docs/test-plan.md` where every risk value is visibly the product of its three factors.

Recompute two rows by hand. If a risk number is not the product of its own stated factors, the agent is asserting rather than calculating — say so in the next prompt and make it fix the table.

**3. Find the determinism boundary**

Run the identical "produce the test plan" prompt a second time, then diff:

```bash
cd $COURSE && git diff docs/test-plan.md
```

Record what held and what moved. Typically the arithmetic and the scope rule are stable while wording varies and a borderline score occasionally flips. This is the central fact about agents: **a rubric constrains, it does not determine.** Everything on Days 5 and 6 is a response to this observation.

```bash
cd $COURSE
git add .github/agents/test-planner.agent.md docs/test-plan.md
git commit -m "feat: test-planner agent and sprint test plan"
```

---

#### Validation Checklist

- [ ] `test-planner.agent.md` carries both the risk formula and the velocity rubric
- [ ] `docs/test-plan.md` has a ranked table with visible factors and effort hours
- [ ] Two risk values recomputed by hand and confirmed
- [ ] The scope split was applied per the rule
- [ ] A second run was diffed and the stable/varying parts recorded
- [ ] Committed

#### Stretch (if you finish early)

Ask Copilot Chat:

```text
Explain the churn score for task search. Which files drove it, and would the score change if you only counted changes under web-app/src?
```

Expected: it re-queries or re-reads the churn data and either defends the row or revises it — updating the file if it revises.

#### Lab Summary

Real project signal — git churn — entered through a tool while the scoring formula stayed in prose where it can be audited and changed in a pull request. You also saw the limit of prompt discipline, which is the requirement that Days 5 and 6 address in code and CI.

---

### Lab 09 — The Test Case Design Agent

**Objective:** Build an agent with no external tools at all that applies formal design techniques — boundary value analysis, equivalence partitioning, decision tables — and generates running Playwright specs that do not duplicate existing coverage.

**Duration:** 45 minutes

**Prerequisites:** Lab 08 complete.

**Tools:** VS Code, Copilot Chat (agent mode), Playwright

---

#### Steps

**1. Write the agent — deliberately with no MCP**

```bash
code $COURSE/.github/agents/test-designer.agent.md
```

Add the following:

```markdown
---
name: test-designer
description: Generates BVA/EP/decision-table/Gherkin designs and Playwright specs from a story and the OpenAPI spec, deduplicated against the existing suite.
tools: ['search', 'read', 'edit']
---
You are a test designer. You work only from repository context — the user story,
api/openapi.yaml, and the existing tests.

Method, in order:
1. DEDUPE FIRST: search tests/ for existing coverage of the feature. List what
   already exists. Never regenerate it.
2. BVA: for every constrained field in the OpenAPI schema (min/max, length,
   format), derive below-min, min, max and above-max values.
3. EP: valid and invalid partitions per field and per enum.
4. Decision table: if the story involves rule combinations (role x state x
   action), write the table and reduce it to test cases.
5. Gherkin: 3-6 scenarios covering the acceptance flow in business language.
6. Playwright: convert the UI scenarios to specs following the conventions in
   tests/web/ — page objects, data-testid selectors, no hard waits.

Write designs to docs/design-notes-<feature>.md and specs to tests/web/.
Every generated spec must run.
```

This agent holds no MCP tools. It proves that repository context plus a strong rubric is often enough — least privilege sometimes means granting nothing.

**2. Run the design pass**

Ask Copilot Chat:

```text
Design and generate the test suite for this story: "As a user I can create a task with a title (1-200 chars), an optional due date (ISO 8601, not in the past), and a priority (low|medium|high). Validation errors are shown inline." Use the coverage focus list in docs/test-plan.md for scope.
```

Expected: it lists the existing task-creation coverage it found **before** generating anything, then writes `docs/design-notes-task-creation.md` with BVA, partitions, decision table and Gherkin, plus new specs under `tests/web/`.

**3. Hand-check the boundaries**

Open the design notes and check the BVA table against `api/openapi.yaml` yourself. For a 1–200 character title the boundary set is 0, 1, 200 and 201. If the agent produced only 1 and 200, it has done equivalence partitioning and called it BVA — a common and consequential error. Tell it so and have it correct the table.

**4. Run the generated specs**

```bash
cd $COURSE
npx playwright test tests/web/ --reporter=line
```

Expected: green. If anything fails, paste the failure back to the agent and have it repair its own spec — do not fix it by hand. Watching an agent debug its own output is the point of the step.

**5. Commit**

```bash
cd $COURSE
git add .github/agents/test-designer.agent.md docs/design-notes-task-creation.md tests/web/
git commit -m "feat: test-designer agent and technique-driven task-creation suite"
```

---

#### Validation Checklist

- [ ] `test-designer.agent.md` limits tools to search/read/edit
- [ ] Dedupe evidence was listed before any generation
- [ ] Design notes contain BVA, EP, decision table and Gherkin sections
- [ ] BVA values hand-checked against the OpenAPI constraints (0/1/200/201 for the title)
- [ ] Generated specs pass `npx playwright test`
- [ ] Committed

#### Stretch (if you finish early)

```bash
grep -rl "task" $COURSE/tests/web/ | head
```

Open a pre-existing spec the agent claimed to overlap and confirm the new specs do not repeat its assertions. If they do:

```text
Your new spec repeats the title-required assertion already covered in tests/web/task-creation.spec.ts. Remove the duplicate and keep only the new boundary cases.
```

#### Lab Summary

Formal design technique became a prompt rubric, applied under one hard rule: dedupe first. An agent's value is the discipline of its method — and this one needed no tools beyond the repository to deliver it.
