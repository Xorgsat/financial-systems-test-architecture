import { Page, Locator } from '@playwright/test';
import { Money } from '../utilities/money.js';

export interface AccountDetails {
  accountId: string;
  accountType: string;
  balanceText: string;
  availableBalanceText: string;
  balanceCents: number;
}

export class AccountActivityPage {
  readonly page: Page;
  readonly accountDetailsDiv: Locator;
  readonly accountIdText: Locator;
  readonly accountTypeText: Locator;
  readonly balanceText: Locator;
  readonly availableBalanceText: Locator;
  readonly transactionTable: Locator;
  readonly transactionRows: Locator;

  constructor(page: Page) {
    this.page = page;
    this.accountDetailsDiv = page.locator('#accountDetails');
    this.accountIdText = page.locator('#accountId');
    this.accountTypeText = page.locator('#accountType');
    this.balanceText = page.locator('#balance');
    this.availableBalanceText = page.locator('#availableBalance');
    this.transactionTable = page.locator('#transactionTable');
    this.transactionRows = page.locator('#transactionTable tbody tr');
  }

  async waitForDetailsLoaded(timeout: number = 15000): Promise<void> {
    await this.accountDetailsDiv.waitFor({ state: 'visible', timeout });
    // Ensure accountId is populated
    await this.page.waitForFunction(
      () => {
        const el = document.querySelector('#accountId');
        return el !== null && el.textContent !== null && el.textContent.trim().length > 0;
      },
      null,
      { timeout }
    );
  }

  async getAccountDetails(): Promise<AccountDetails> {
    await this.waitForDetailsLoaded();
    const accountId = (await this.accountIdText.textContent())?.trim() || '';
    const accountType = (await this.accountTypeText.textContent())?.trim() || '';
    const balanceText = (await this.balanceText.textContent())?.trim() || '';
    const availableBalanceText = (await this.availableBalanceText.textContent())?.trim() || '';

    return {
      accountId,
      accountType,
      balanceText,
      availableBalanceText,
      balanceCents: Money.parseUiAmount(balanceText),
    };
  }

  async getTransactionRowCount(): Promise<number> {
    await this.transactionTable.waitFor({ state: 'visible', timeout: 10000 });
    return await this.transactionRows.count();
  }
}
