import { Page, Locator } from '@playwright/test';

export interface TransferResult {
  amountResultText: string;
  fromAccountIdResultText: string;
  toAccountIdResultText: string;
}

export class TransferPage {
  readonly page: Page;
  readonly amountInput: Locator;
  readonly fromAccountSelect: Locator;
  readonly toAccountSelect: Locator;
  readonly transferButton: Locator;
  readonly resultContainer: Locator;
  readonly amountResultText: Locator;
  readonly fromAccountIdResultText: Locator;
  readonly toAccountIdResultText: Locator;
  readonly amountEmptyError: Locator;
  readonly amountInvalidError: Locator;
  readonly serverErrorContainer: Locator;
  readonly serverErrorMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.amountInput = page.locator('input#amount');
    this.fromAccountSelect = page.locator('select#fromAccountId');
    this.toAccountSelect = page.locator('select#toAccountId');
    this.transferButton = page.locator('input[type="submit"][value="Transfer"]');
    this.resultContainer = page.locator('#showResult');
    this.amountResultText = page.locator('#amountResult');
    this.fromAccountIdResultText = page.locator('#fromAccountIdResult');
    this.toAccountIdResultText = page.locator('#toAccountIdResult');
    // ParaBank has duplicate id="amount.errors" which remain hidden because transferForm lacks client validation
    this.amountEmptyError = page.locator('p#amount\\.errors', { hasText: 'cannot be empty' });
    this.amountInvalidError = page.locator('p#amount\\.errors', { hasText: 'valid amount' });
    this.serverErrorContainer = page.locator('#showError');
    this.serverErrorMessage = page.locator('#showError p.error');
  }

  async goto(): Promise<void> {
    await this.page.goto('transfer.htm', { waitUntil: 'domcontentloaded' });
  }

  /**
   * Wait for account dropdowns to be populated via client-side AJAX.
   */
  async waitForAccountsLoaded(timeout: number = 15000): Promise<void> {
    await this.fromAccountSelect.waitFor({ state: 'visible', timeout });
    await this.page.waitForFunction(
      () => {
        const fromSel = document.querySelector('select#fromAccountId') as HTMLSelectElement | null;
        const toSel = document.querySelector('select#toAccountId') as HTMLSelectElement | null;
        return (
          fromSel !== null &&
          toSel !== null &&
          fromSel.options.length > 0 &&
          toSel.options.length > 0
        );
      },
      null,
      { timeout }
    );
  }

  async transferFunds(amount: string, fromAccountId: string, toAccountId: string): Promise<TransferResult> {
    await this.waitForAccountsLoaded();
    await this.amountInput.fill(amount);
    await this.fromAccountSelect.selectOption(fromAccountId);
    await this.toAccountSelect.selectOption(toAccountId);

    await this.transferButton.click();

    await this.resultContainer.waitFor({ state: 'visible', timeout: 15000 });

    const amountResult = (await this.amountResultText.textContent())?.trim() || '';
    const fromResult = (await this.fromAccountIdResultText.textContent())?.trim() || '';
    const toResult = (await this.toAccountIdResultText.textContent())?.trim() || '';

    return {
      amountResultText: amountResult,
      fromAccountIdResultText: fromResult,
      toAccountIdResultText: toResult,
    };
  }

  async submitRawAmount(amount: string): Promise<void> {
    await this.waitForAccountsLoaded();
    await this.amountInput.fill(amount);
    await this.transferButton.click();
  }
}
