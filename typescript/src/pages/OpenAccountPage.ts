import { Page, Locator } from '@playwright/test';

export class OpenAccountPage {
  readonly page: Page;
  readonly typeSelect: Locator;
  readonly fromAccountSelect: Locator;
  readonly openAccountButton: Locator;
  readonly resultContainer: Locator;
  readonly newAccountIdLink: Locator;

  constructor(page: Page) {
    this.page = page;
    this.typeSelect = page.locator('select#type');
    this.fromAccountSelect = page.locator('select#fromAccountId');
    this.openAccountButton = page.locator('input[type="button"][value="Open New Account"]');
    this.resultContainer = page.locator('#openAccountResult');
    this.newAccountIdLink = page.locator('#newAccountId');
  }

  async goto(): Promise<void> {
    await this.page.goto('openaccount.htm', { waitUntil: 'domcontentloaded' });
  }

  /**
   * Wait for fromAccountId select element to have options populated via AJAX.
   */
  async waitForAccountsLoaded(timeout: number = 15000): Promise<void> {
    await this.fromAccountSelect.waitFor({ state: 'visible', timeout });
    await this.page.waitForFunction(
      () => {
        const select = document.querySelector('select#fromAccountId') as HTMLSelectElement | null;
        return select !== null && select.options.length > 0;
      },
      null,
      { timeout }
    );
  }

  async openAccount(accountType: 'CHECKING' | 'SAVINGS' = 'SAVINGS'): Promise<string> {
    await this.waitForAccountsLoaded();
    const typeValue = accountType === 'CHECKING' ? '0' : '1';
    await this.typeSelect.selectOption(typeValue);

    await this.openAccountButton.click();

    // Wait for result container to be visible
    await this.resultContainer.waitFor({ state: 'visible', timeout: 15000 });
    const newAccountId = (await this.newAccountIdLink.textContent())?.trim() || '';
    return newAccountId;
  }
}
