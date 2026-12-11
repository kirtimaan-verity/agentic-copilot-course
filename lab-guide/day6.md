# Agentic AI for Automation Engineers with GitHub Copilot
# Lab Guide — Day 6

*Day 6 · 9:00–13:00 · Lab 16, the n8n and Dify demos, catch-up and course close*

> **How to use this guide**
> Each lab has an objective, prerequisites, numbered steps, a validation checklist
> and a summary. Complete them **in order** — every lab builds on an artefact
> created earlier, and Lab 16 uses the Playwright MCP server from Lab 11.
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
| **Lab 16** | Run an Autonomous Exploratory Session | 45 |

After Lab 16 and the n8n and Dify sessions there is an hour of catch-up. Finish in this order: **Lab 15, Lab 16, Lab 14**, then commit and push everything to your fork. Your fork is what you take home.

## Start of Day 6: get today's updates (1 minute)

```bash
cd $COURSE
git checkout main
git pull --no-rebase --no-edit https://github.com/kirtimaan-verity/agentic-copilot-course.git main
git push origin main
```

---

### Lab 16 — Run an Autonomous Exploratory Session

**Objective:** Give an agent a charter rather than a script, let it explore the application on its own, and debrief its findings as a human — the last and most autonomous agent, deliberately paired with the strongest human check.

**Duration:** 45 minutes

**Prerequisites:** Lab 11 complete (Playwright MCP configured in `.vscode/mcp.json`). The course app's API and web app running (step 1).

**Tools:** VS Code, Copilot Chat (agent mode), Playwright MCP

---

#### Steps

**1. Start the app and write the charter**

```bash
cd $COURSE
npm run start:api & npm run dev     # leave this terminal running; use a second terminal for the rest
mkdir -p docs/sessions
code docs/sessions/charter-task-list.md
```

Add the following:

```markdown
# Session Charter — Task Creation, Search and Filtering
Mission: explore task creation, search, status filtering and deletion for anomalies.
Areas: task form, validation messages, search box, status filter, delete, task list refresh.
Time-box: 20 minutes of navigation.
Out of scope: login/auth, admin screens, destructive bulk actions.
```

The charter is the contract. Everything the agent is allowed to do is in it — this is how you bound an agent whose steps you deliberately do not control.

**2. Write the agent**

```bash
code $COURSE/.github/agents/explorer.agent.md
```

Add the following:

```markdown
---
name: explorer
description: Runs a charter-driven exploratory session via the browser and writes an SBTM session note with a triaged bug list.
tools: ['search', 'read', 'edit', 'playwright/*']
---
You are an exploratory tester running a session under SBTM.

Rules:
- The charter file the user names is your contract: stay in its areas, respect
  its out-of-scope list, stop at its time-box (approximate by navigations, ~1/min).
- At each step: act, then observe — screenshot and read the accessibility tree.
- Anomaly heuristics: console errors; dead ends with no path back; validation
  that accepts bad input; label, tab-order or accessible-name gaps; state that
  changes with no feedback; inconsistent wording.
- For every anomaly: numbered reproduction steps, expected vs actual, screenshot ref.

Output docs/sessions/session-<YYYY-MM-DD>.md with: Charter (link), Coverage
(what you visited), Session Notes (chronological), Bugs (ID, Summary, Severity
P1-P3, repro ref), Questions for the team.

End by stating: this note is a draft for the human debrief — findings are
proposals, not verdicts.
```

**3. Run the session**

Ask Copilot Chat:

```text
Run an exploratory session against http://localhost:3000 using docs/sessions/charter-task-list.md.
```

Expected: 15–25 navigate-and-observe cycles visible as tool calls, then a session note with all five sections and a handful of anomalies. Watch it work — this is the only lab where you cannot predict the next step, which is the point.

**4. Debrief — the human half of SBTM**

Read the note as the debrief lead, and apply the only test that matters: **is each bug reproducible from its steps alone?** Pick one and verify it by hand. Then close the loop:

```text
In the debrief we rejected bug B-3 (works as designed) and promoted B-1 to P1. Update the session note and add a Debrief Outcome section recording who decided what.
```

```bash
cd $COURSE
git add .github/agents/explorer.agent.md docs/sessions/
git commit -m "feat: exploratory testing agent with SBTM charter and session note"
```

---

#### Validation Checklist

- [ ] `explorer.agent.md` treats the charter as its scope contract
- [ ] The session stayed inside the charter areas and the time-box
- [ ] The session note has Charter, Coverage, Notes, Bugs and Questions sections
- [ ] Every bug has numbered repro steps and a screenshot reference
- [ ] One bug was hand-verified and the debrief outcome recorded
- [ ] Committed

#### Lab Summary

The agent ran the session; the debrief stayed human. That division — the agent drafts coverage and evidence, people judge severity and product intent — is the right last word for the course. Agents propose. People decide.

---

## After the Course

You leave with nine agent files in `.github/agents/`, a code orchestrator, a CI merge
gate, and the instruction and prompt files underneath them — all in version control and
reviewable as prose in a pull request.

The most useful next step is to pick one agent and rebuild it against your own systems.
The requirements analyst and the closure agent are the usual first choices: both need
only read access, both produce something a person was already writing by hand, and both
fail visibly rather than silently.

One principle is worth carrying out of the room ahead of any technique in this guide:
**agents propose, people decide.** Every guardrail you built — the tool lists, the
read-only server, the tests-only rule, the approval gates, the human debrief — exists to
keep that relationship the right way round.
