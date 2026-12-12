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

  test('creates a high-priority task', async ({ page }) => {
    const title = 'Buy groceries';
    await list.clickNewTask();
    await form.fillTitle(title);
    await form.setPriority('high');

    const responsePromise = page.waitForResponse(
      (r) => r.url().includes('/tasks') && r.request().method() === 'POST'
    );
    await form.submit();
    const response = await responsePromise;
    expect(response.status(), 'Task creation should succeed').toBe(201);
    const task: { id: number } = await response.json();
    const card = list.taskList.getByTestId('task-card')
      .and(page.locator(`[data-task-id="${task.id}"]`));

    await expect(card, 'New task should appear in the list after creation').toBeVisible();
    await expect(card.getByTestId('task-card-title')).toHaveText(title);
    await expect(card.locator('.task-badge.priority-high')).toHaveText('high');
  });

  test('rejects an empty title with an error message', async () => {
    /** Verifies client-side validation blocks empty titles. */
    await list.clickNewTask();
    await form.submit();
    const error = await form.getErrorMessage();
    expect(error, 'Error message should mention the title is required').toContain('Title is required');
  });
});
