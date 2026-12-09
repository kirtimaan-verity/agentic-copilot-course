import { defineConfig, devices } from '@playwright/test';

// Run from the repository root:  npx playwright test tests/web/
// Playwright starts the API (port 3001) and the web app (port 3000) itself,
// or reuses them if they are already running.

export default defineConfig({
  testDir: './tests/web',
  snapshotDir: './tests/web/__snapshots__',
  fullyParallel: true,
  reporter: process.env.CI ? 'line' : 'html',
  timeout: 30_000,
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: [
    {
      command: 'node api/server.js',
      url: 'http://localhost:3001/health',
      reuseExistingServer: true,
      timeout: 30_000,
    },
    {
      command: 'npm run dev --workspace web-app',
      url: 'http://localhost:3000',
      reuseExistingServer: true,
      timeout: 60_000,
    },
  ],
});
