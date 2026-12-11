#!/usr/bin/env python3
"""Framework-free STLC orchestrator: Lab 14 STARTER SKELETON.

The plumbing is done: MCP calls, the five steps, the state file and the CLI.
You write the control flow: complete the five TODOs below and nothing else.

    python pipeline.py run      # start fresh: every step back to pending
    python pipeline.py resume   # continue from pipeline_state.json
    python pipeline.py status   # print the state file
"""
import argparse
import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]          # the course repository
STATE_FILE = ROOT / "pipeline_state.json"
OUT_DIR = ROOT / "docs" / "pipeline"
JIRA = ["node", "tools/mcp-jira-mock/server.js"]     # jira-mock (Lab 06)
LOCAL = ["node", "tools/mcp-local/server.js"]        # course-data (Lab 06)
EPIC = "CAC-101"


class StepFailed(Exception):
    """A step failed after all its attempts."""


# ---- MCP plumbing --------------------------------------------------------

async def _call(server, tool, args):
    params = StdioServerParameters(command=server[0], args=server[1:], cwd=str(ROOT))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return await session.call_tool(tool, args)


async def call_tool(server, tool, args=None):
    """Start one MCP server over stdio, call one tool, return its text. Raises on any error."""
    try:
        result = await asyncio.wait_for(_call(server, tool, args or {}), timeout=30)
    except Exception as exc:
        while isinstance(exc, BaseExceptionGroup) and exc.exceptions:
            exc = exc.exceptions[0]                    # report the real cause, not the wrapper
        raise RuntimeError(f"{tool}: cannot reach {server[-1]} ({exc or type(exc).__name__})") from None
    text = "\n".join(c.text for c in result.content if getattr(c, "text", None))
    failed = getattr(result, "isError", None) or getattr(result, "is_error", None)
    if failed or text.startswith("Error"):
        raise RuntimeError(f"{tool}: {text[:200]}")
    return text


def write_out(name, text):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"{name}.md").write_text(f"# {name}\n\n```\n{text[:4000]}\n```\n", encoding="utf-8")


# ---- the five steps (finished: the point of the lab is orchestration) ---

async def analyse():
    epic = await call_tool(JIRA, "get_epic", {"epic_key": EPIC})
    acs = await call_tool(JIRA, "get_acceptance_criteria", {"epic_key": EPIC})
    write_out("analyse", epic + "\n\n" + acs)


async def plan():
    backlog = await call_tool(LOCAL, "get_backlog")
    churn = await call_tool(LOCAL, "get_git_churn", {"days": 30})
    write_out("plan", backlog + "\n\n-- churn (30 days) --\n" + churn)


async def design():
    print("  design: listing existing tests ...")
    await asyncio.sleep(3)                 # time to see interleaving, and to press Ctrl+C
    write_out("design", await call_tool(LOCAL, "list_test_files"))
    print("  design: written")


async def data():
    print("  data: reading the attachment policy ...")
    await asyncio.sleep(3)
    write_out("data", await call_tool(JIRA, "search_confluence", {"query": "attachment"}))
    print("  data: written")


async def close():
    report = ROOT / "reports" / "pytest-report.json"
    if not report.exists():
        write_out("close", "No reports/pytest-report.json: run the Lab 12 report commands first.")
        return
    s = json.loads(report.read_text()).get("summary", {})
    total, passed = s.get("total", 0), s.get("passed", 0)
    rate = 100.0 * passed / total if total else 0.0
    write_out("close", f"passed {passed} of {total}: pass rate {rate:.1f}%  (reports/pytest-report.json summary)")


STEPS = [("analyse", analyse), ("plan", plan), ("design", design), ("data", data), ("close", close)]
PARALLEL = ("design", "data")              # these two run together
GATED = "close"                            # a person approves before this one


# ---- state ---------------------------------------------------------------

def fresh_state():
    return {name: {"status": "pending", "at": None} for name, _ in STEPS}


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    state = fresh_state()
    save_state(state)
    return state


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2))


def mark(state, step, status):
    """Set pending | running | done | failed, with a timestamp, and save at once."""
    state[step] = {"status": status, "at": datetime.now().isoformat(timespec="seconds")}
    save_state(state)


def print_status():
    for name, entry in load_state().items():
        print(f"{name:8s} {entry['status']:8s} {entry['at'] or ''}")


# ---- orchestration: YOUR PART --------------------------------------------

async def run_step(state, name, fn):
    # TODO 2: up to 3 attempts. mark() "running" before each attempt and "done" on success.
    #         On an exception, print it and wait 1s, 2s, then 4s (exponential backoff).
    #         After the third failure: mark "failed" and raise StepFailed(name).
    raise NotImplementedError("TODO 2: run_step")


async def run_parallel(state, steps):
    # TODO 3: run every (name, fn) in steps concurrently with asyncio.gather.
    #         Both must succeed before the pipeline moves on.
    raise NotImplementedError("TODO 3: run_parallel")


def approve(name):
    # TODO 4: ask input(f"approve {name} phase? [y/N] ") and return True only for "y".
    raise NotImplementedError("TODO 4: approve")


async def run_steps(state):
    # TODO 1: run STEPS in order.
    #         - SKIP a step whose status is "done": enforced here, in code.
    #         - A step left "running" by a killed run is NOT done, so it re-runs.
    #         - Run the PARALLEL pair through run_parallel (only the ones not yet done).
    #         - Before GATED, call approve(); if refused, print a message and stop cleanly.
    raise NotImplementedError("TODO 1: run_steps")


async def run_pipeline(resume):
    # TODO 5: load the state (main() has already reset it for "run"),
    #         call run_steps, and print where the outputs are when every step is done.
    raise NotImplementedError("TODO 5: run_pipeline")


# ---- CLI (finished) ------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Framework-free STLC orchestrator")
    parser.add_argument("command", choices=["run", "resume", "status"])
    cmd = parser.parse_args().command
    if cmd == "status":
        print_status()
        return
    if cmd == "run":
        save_state(fresh_state())
    try:
        asyncio.run(run_pipeline(resume=(cmd == "resume")))
    except StepFailed as e:
        print(f"FAILED: step '{e}' failed after 3 attempts. Fix it, then: python pipeline.py resume")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\ninterrupted: state saved. Continue with: python pipeline.py resume")
        sys.exit(130)


if __name__ == "__main__":
    main()
