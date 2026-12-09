import { test, expect } from '@playwright/test';
import { TaskFormPage } from './pages/TaskFormPage';
import { TaskListPage } from './pages/TaskListPage';

// ============================================================
// Playwright test for task creation.
// Demonstrates: Page Object Model, getByTestId locators,
// waitForResponse (not waitForTimeout), assertion messages.
// ============================================================

test.describe('Task Creation', () => {
  let form: TaskFormPage;
  let list: TaskListPage;

  test.beforeEach(async ({ page }) => {
    list = new TaskListPage(page);
    form = new TaskFormPage(page);
    await list.navigateTo();
  });

  test('creates a task with all fields', async ({ page }) => {
    /** Verifies a task is created and appears in the list. */
    const title = `Buy groceries ${Date.now()}`;   // unique, so the test can be re-run
    await list.clickNewTask();
    await form.fillTitle(title);
    await form.setPriority('high');

    const responsePromise = page.waitForResponse(
      (r) => r.url().includes('/tasks') && r.request().method() === 'POST' && r.status() === 201
    );
    await form.submit();
    await responsePromise;

    await expect(
      list.getTaskByTitle(title),
      'New task should appear in the list after creation'
    ).toBeVisible();
  });

  test('rejects an empty title with an error message', async () => {
    /** Verifies client-side validation blocks empty titles. */
    await list.clickNewTask();
    await form.submit();
    const error = await form.getErrorMessage();
    expect(error, 'Error message should mention the title is required').toContain('Title is required');
  });
});
