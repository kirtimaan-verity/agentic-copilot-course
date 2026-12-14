import { Page, Locator } from '@playwright/test';

// ============================================================
// TaskFormPage — Page Object for the task form.
// Participants generate their own version with Copilot; this file
// is here so the suite runs out of the box and gives a comparison.
// Prefer accessible roles where available; use test IDs for other controls.
// ============================================================

export class TaskFormPage {
  private page: Page;
  readonly titleInput: Locator;
  readonly descriptionInput: Locator;
  readonly dueDateInput: Locator;
  readonly prioritySelect: Locator;
  readonly submitBtn: Locator;
  readonly cancelBtn: Locator;
  readonly errorMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.titleInput = page.getByTestId('task-title');
    this.descriptionInput = page.getByTestId('task-description');
    this.dueDateInput = page.getByTestId('task-due-date');
    this.prioritySelect = page.getByTestId('task-priority');
    this.submitBtn = page.getByRole('button', { name: 'Create Task' });
    this.cancelBtn = page.getByTestId('cancel-btn');
    this.errorMessage = page.getByTestId('error-message');
  }

  async fillTitle(title: string): Promise<void> {
    await this.titleInput.fill(title);
  }

  async fillDescription(text: string): Promise<void> {
    await this.descriptionInput.fill(text);
  }

  async setDueDate(date: string): Promise<void> {
    await this.dueDateInput.fill(date);
  }

  async setPriority(priority: 'low' | 'medium' | 'high'): Promise<void> {
    await this.prioritySelect.selectOption(priority);
  }

  async submit(): Promise<void> {
    await this.submitBtn.click();
  }

  async cancel(): Promise<void> {
    await this.cancelBtn.click();
  }

  async getErrorMessage(): Promise<string> {
    return (await this.errorMessage.innerText()).trim();
  }
}
