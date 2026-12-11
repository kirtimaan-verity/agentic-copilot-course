#!/usr/bin/env node
// ============================================================
// course-data MCP server: project signals for the course agents
//
// Tools:
//   get_backlog()        — the sprint backlog from backlog.json
//   get_git_churn(days)  — per-file lines changed in the last N days (default 30)
//   list_test_files()    — .spec.ts and test_*.py files under tests/, with line counts
//
// Transport: stdio. Logs go to stderr (stdout is the MCP protocol).
// ============================================================

const { McpServer } = require('@modelcontextprotocol/sdk/server/mcp.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const { z } = require('zod');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const REPO_ROOT = path.join(__dirname, '..', '..');

function log(msg) {
  process.stderr.write(`[course-data] ${msg}\n`);
}

function countLines(file) {
  try {
    return fs.readFileSync(file, 'utf8').split('\n').length;
  } catch {
    return 0;
  }
}

function walkTests(dir, acc) {
  let entries = [];
  try {
    entries = fs.readdirSync(dir, { withFileTypes: true });
  } catch {
    return acc;
  }
  for (const e of entries) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (e.name === 'node_modules' || e.name === '__pycache__') continue;
      walkTests(full, acc);
    } else if (e.name.endsWith('.spec.ts') || (e.name.startsWith('test_') && e.name.endsWith('.py'))) {
      acc.push({ path: path.relative(REPO_ROOT, full).split(path.sep).join('/'), lines: countLines(full) });
    }
  }
  return acc;
}

const server = new McpServer({ name: 'course-data', version: '1.0.0' });

server.tool('get_backlog', 'Returns the sprint backlog items', {}, async () => {
  try {
    const p = path.join(__dirname, 'backlog.json');
    return { content: [{ type: 'text', text: fs.readFileSync(p, 'utf8') }] };
  } catch (e) {
    return { content: [{ type: 'text', text: `Error: ${e.message}` }] };
  }
});

server.tool(
  'get_git_churn',
  'Per-file lines-changed map for the last N days (default 30)',
  { days: z.number().int().positive().optional().describe('Window in days, default 30') },
  async ({ days }) => {
    const window = days || 30;
    return new Promise((resolve) => {
      const proc = spawn('git', ['log', `--since=${window} days ago`, '--numstat', '--format='], {
        cwd: REPO_ROOT,
        stdio: ['pipe', 'pipe', 'pipe'],
      });
      let out = '';
      let err = '';
      proc.stdout.on('data', (d) => (out += d));
      proc.stderr.on('data', (d) => (err += d));
      proc.on('close', (code) => {
        if (code !== 0) {
          resolve({ content: [{ type: 'text', text: `Error: git log failed: ${err}` }] });
          return;
        }
        const churn = {};
        for (const line of out.split('\n')) {
          const m = line.match(/^(\d+)\t(\d+)\t(.+)$/);
          if (!m) continue;
          churn[m[3]] = (churn[m[3]] || 0) + parseInt(m[1], 10) + parseInt(m[2], 10);
        }
        const sorted = Object.entries(churn).sort((a, b) => b[1] - a[1]);
        const text = sorted.length
          ? sorted.map(([f, n]) => `${n}\t${f}`).join('\n')
          : 'No commits in the window — treat churn as 1 for all areas.';
        resolve({ content: [{ type: 'text', text }] });
      });
      proc.on('error', (e) => resolve({ content: [{ type: 'text', text: `Error: ${e.message}` }] }));
    });
  }
);

server.tool('list_test_files', 'Lists all test files with their line counts', {}, async () => {
  const files = walkTests(path.join(REPO_ROOT, 'tests'), []);
  const text = files.length
    ? files.map((f) => `${f.path} (${f.lines} lines)`).join('\n')
    : 'No test files found yet.';
  return { content: [{ type: 'text', text }] };
});

async function main() {
  log('course-data MCP server running');
  await server.connect(new StdioServerTransport());
}

main().catch((e) => {
  log(`fatal: ${e.message}`);
  process.exit(1);
});
