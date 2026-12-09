import { Page, Locator } from '@playwright/test';

// ============================================================
// TaskListPage — Page Object for the task list.
// ============================================================

export class TaskListPage {
  private page: Page;
  readonly newTaskBtn: Locator;
  readonly searchInput: Locator;
  readonly statusFilter: Locator;
  readonly taskList: Locator;

  constructor(page: Page) {
    this.page = page;
    this.newTaskBtn = page.getByTestId('new-task-btn');
    this.searchInput = page.getByTestId('search-input');
    this.statusFilter = page.getByTestId('filter-status');
    this.taskList = page.getByTestId('task-list');
  }

  async navigateTo(): Promise<void> {
    await this.page.goto('/');
  }

  async clickNewTask(): Promise<void> {
    await this.newTaskBtn.click();
  }

  getTaskByTitle(title: string): Locator {
    return this.page.getByTestId('task-card').filter({ hasText: title });
  }

  async search(term: string): Promise<void> {
    await this.searchInput.fill(term);
  }

  async filterByStatus(status: string): Promise<void> {
    await this.statusFilter.selectOption(status);
  }
}
