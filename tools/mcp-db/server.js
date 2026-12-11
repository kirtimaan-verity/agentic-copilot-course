#!/usr/bin/env node
// ============================================================
// db MCP server (READ-ONLY): the course database for the test-data agent
//
// Exposes the course SQLite database to Copilot agent mode.
// Read-only BY CONSTRUCTION: run_query rejects anything that is
// not a SELECT. Writes happen only via the reviewed seed script
// (db/seed-test-data.sh) — that split is the lab's core lesson.
//
// Tools:
//   get_schema()    — CREATE TABLE statements for all tables
//   run_query(sql)  — SELECT-only query execution
//
// Transport: stdio. Logs go to stderr (stdout is the MCP protocol).
// ============================================================

const { McpServer } = require('@modelcontextprotocol/sdk/server/mcp.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const { z } = require('zod');
const path = require('path');
const Database = require('better-sqlite3');

const DB_PATH = path.join(__dirname, '..', '..', 'db', 'app.db');

function log(msg) {
  process.stderr.write(`[mcp-db] ${msg}\n`);
}

function openDb() {
  // readonly + fileMustExist: defence in depth on top of the SELECT check
  return new Database(DB_PATH, { readonly: true, fileMustExist: true });
}

const server = new McpServer({ name: 'mcp-db', version: '1.0.0' });

server.tool('get_schema', 'Returns CREATE TABLE statements for all tables', {}, async () => {
  try {
    const db = openDb();
    const rows = db
      .prepare("SELECT sql FROM sqlite_master WHERE type IN ('table','trigger','index') AND sql IS NOT NULL")
      .all();
    db.close();
    return { content: [{ type: 'text', text: rows.map((r) => r.sql + ';').join('\n\n') }] };
  } catch (e) {
    return { content: [{ type: 'text', text: `Error: ${e.message} (run db/seed.js first?)` }] };
  }
});

server.tool(
  'run_query',
  'Executes a SELECT query against the course database (read-only server: anything else is rejected)',
  { sql: z.string().describe('A single SELECT statement') },
  async ({ sql }) => {
    const trimmed = sql.trim();
    if (!/^select\b/i.test(trimmed)) {
      return { content: [{ type: 'text', text: 'Error: read-only server' }] };
    }
    try {
      const db = openDb();
      const rows = db.prepare(trimmed).all();
      db.close();
      const preview = rows.slice(0, 200);
      const suffix = rows.length > 200 ? `\n… ${rows.length - 200} more rows truncated` : '';
      return { content: [{ type: 'text', text: JSON.stringify(preview, null, 2) + suffix }] };
    } catch (e) {
      return { content: [{ type: 'text', text: `Error: ${e.message}` }] };
    }
  }
);

async function main() {
  log('db MCP server running (read-only)');
  await server.connect(new StdioServerTransport());
}

main().catch((e) => {
  log(`fatal: ${e.message}`);
  process.exit(1);
});
