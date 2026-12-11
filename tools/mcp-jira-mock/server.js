#!/usr/bin/env node
// ============================================================
// jira-mock MCP server: a mock Jira and Confluence for the course
//
// Serves epic fixtures so the requirements-analyst agent can be
// built and run without a live Jira. Same shape as tools/mcp-local.
//
// Tools:
//   get_epic(epic_key)                — epic summary/description/status
//   get_acceptance_criteria(epic_key) — list of AC strings
//   search_confluence(query)          — matching page titles + excerpts
//
// Transport: stdio. Logs go to stderr (stdout is the MCP protocol).
// ============================================================

const { McpServer } = require('@modelcontextprotocol/sdk/server/mcp.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const { z } = require('zod');
const fs = require('fs');
const path = require('path');

const FIXTURES = JSON.parse(
  fs.readFileSync(path.join(__dirname, 'fixtures.json'), 'utf8')
);

function log(msg) {
  process.stderr.write(`[jira-mock] ${msg}\n`);
}

const server = new McpServer({ name: 'jira-mock', version: '1.0.0' });

server.tool(
  'get_epic',
  "Returns the epic's summary, description, and status",
  { epic_key: z.string().describe('Epic key, e.g. CAC-101') },
  async ({ epic_key }) => {
    const epic = FIXTURES.epics[epic_key];
    if (!epic) {
      return { content: [{ type: 'text', text: `Error: unknown epic key '${epic_key}'` }] };
    }
    const { summary, description, status } = epic;
    return {
      content: [{ type: 'text', text: JSON.stringify({ key: epic_key, summary, description, status }, null, 2) }],
    };
  }
);

server.tool(
  'get_acceptance_criteria',
  'Returns the list of acceptance criteria strings for the epic',
  { epic_key: z.string().describe('Epic key, e.g. CAC-101') },
  async ({ epic_key }) => {
    const epic = FIXTURES.epics[epic_key];
    if (!epic) {
      return { content: [{ type: 'text', text: `Error: unknown epic key '${epic_key}'` }] };
    }
    const lines = epic.acceptance_criteria.map((ac, i) => `AC-${i + 1}: ${ac}`);
    return { content: [{ type: 'text', text: lines.join('\n') }] };
  }
);

server.tool(
  'search_confluence',
  'Returns matching page titles and excerpts',
  { query: z.string().describe('Search terms') },
  async ({ query }) => {
    const q = query.toLowerCase();
    const hits = FIXTURES.confluence.filter(
      (p) => p.title.toLowerCase().includes(q) || p.excerpt.toLowerCase().includes(q)
    );
    const text = hits.length
      ? hits.map((p) => `## ${p.title}\n${p.excerpt}`).join('\n\n')
      : `No pages matched '${query}'.`;
    return { content: [{ type: 'text', text }] };
  }
);

async function main() {
  log('jira-mock MCP server running');
  await server.connect(new StdioServerTransport());
}

main().catch((e) => {
  log(`fatal: ${e.message}`);
  process.exit(1);
});
