import { test, expect } from '@playwright/test';

// Older UI checks, written before the page objects were introduced.

test('test list', async ({ page }) => {
  await page.goto('http://localhost:3000/');
  await page.waitForTimeout(3000);
  const items = await page.locator('.task-list li').count();
  expect(items).toBeGreaterThan(0);
});

test('filter', async ({ page }) => {
  await page.goto('http://localhost:3000/');
  await page.locator('div.task-list-toolbar > select').selectOption('completed');
  await page.waitForTimeout(2000);
  await expect(page.locator('xpath=//ul[@class="task-list"]')).toBeVisible();
});
