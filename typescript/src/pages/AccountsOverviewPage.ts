import { Page, Locator } from '@playwright/test';
import { Money } from '../utilities/money.js';

export interface AccountRow {
  accountId: string;
  balanceText: string;
  availableAmountText: string;
  balanceCents: number;
}

export class AccountsOverviewPage {
  readonly page: Page;
  readonly accountTable: Locator;
  readonly tableRows: Locator;
  readonly totalBalanceCell: Locator;

  constructor(page: Page) {
    this.page = page;
    this.accountTable = page.locator('#accountTable');
    this.tableRows = page.locator('#accountTable tbody tr');
    this.totalBalanceCell = page.locator('#accountTable tbody tr:last-child td:nth-child(2)');
  }

  async goto(): Promise<void> {
    await this.page.goto('overview.htm', { waitUntil: 'domcontentloaded' });
  }

  /**
   * Wait for client-side AJAX call to populate the accounts table rows.
   */
  async waitForAccountsLoaded(minRows: number = 1, timeout: number = 15000): Promise<void> {
    await this.accountTable.waitFor({ state: 'visible', timeout });
    // In ParaBank, overview.htm appends account rows and then a total row at the end
    await this.page.waitForFunction(
      (min) => {
        const rows = document.querySelectorAll('#accountTable tbody tr');
        return rows.length >= min;
      },
      minRows,
      { timeout }
    );
  }

  async getAccountRows(): Promise<AccountRow[]> {
    await this.waitForAccountsLoaded();
    const count = await this.tableRows.count();
    const rows: AccountRow[] = [];

    // The last row is often the Total row ("Total", "$xxx.xx")
    for (let i = 0; i < count; i++) {
      const row = this.tableRows.nth(i);
      const cells = row.locator('td');
      const cellCount = await cells.count();
      if (cellCount >= 3) {
        const accountId = (await cells.nth(0).textContent())?.trim() || '';
        const balanceText = (await cells.nth(1).textContent())?.trim() || '';
        const availableAmountText = (await cells.nth(2).textContent())?.trim() || '';

        // Ignore if this is the footer row or header
        if (accountId && !accountId.toLowerCase().includes('total')) {
          rows.push({
            accountId,
            balanceText,
            availableAmountText,
            balanceCents: Money.parseUiAmount(balanceText),
          });
        }
      }
    }
    return rows;
  }

  async clickAccount(accountId: string): Promise<void> {
    const accountLink = this.page.getByRole('link', { name: accountId });
    await accountLink.click();
  }
}
