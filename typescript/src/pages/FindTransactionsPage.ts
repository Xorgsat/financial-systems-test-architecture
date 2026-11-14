import { Page, Locator } from '@playwright/test';

export class FindTransactionsPage {
  readonly page: Page;
  readonly accountSelect: Locator;
  readonly transactionIdInput: Locator;
  readonly findByIdButton: Locator;
  readonly amountInput: Locator;
  readonly findByAmountButton: Locator;
  readonly transactionTable: Locator;
  readonly transactionRows: Locator;

  constructor(page: Page) {
    this.page = page;
    this.accountSelect = page.locator('select#accountId');
    this.transactionIdInput = page.locator('input#transactionId');
    this.findByIdButton = page.locator('button#findById');
    this.amountInput = page.locator('input#amount');
    this.findByAmountButton = page.locator('button#findByAmount');
    this.transactionTable = page.locator('#transactionTable');
    this.transactionRows = page.locator('#transactionTable tbody tr');
  }

  async goto(): Promise<void> {
    await this.page.goto('findtrans.htm', { waitUntil: 'domcontentloaded' });
  }

  async waitForAccountsLoaded(timeout: number = 15000): Promise<void> {
    await this.accountSelect.waitFor({ state: 'visible', timeout });
    await this.page.waitForFunction(
      () => {
        const select = document.querySelector('select#accountId') as HTMLSelectElement | null;
        return select !== null && select.options.length > 0;
      },
      null,
      { timeout }
    );
  }

  async findByAmount(amount: string): Promise<number> {
    await this.waitForAccountsLoaded();
    await this.amountInput.fill(amount);
    await this.findByAmountButton.click();
    await this.transactionTable.waitFor({ state: 'visible', timeout: 15000 });
    return await this.transactionRows.count();
  }
}
