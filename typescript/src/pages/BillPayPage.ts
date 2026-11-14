import { Page, Locator } from '@playwright/test';

export interface BillPayData {
  payeeName: string;
  street: string;
  city: string;
  state: string;
  zipCode: string;
  phoneNumber: string;
  accountNumber: string;
  amount: string;
}

export interface BillPayResultUI {
  payeeName: string;
  amount: string;
  fromAccountId: string;
}

export class BillPayPage {
  readonly page: Page;
  readonly payeeNameInput: Locator;
  readonly streetInput: Locator;
  readonly cityInput: Locator;
  readonly stateInput: Locator;
  readonly zipCodeInput: Locator;
  readonly phoneInput: Locator;
  readonly accountNumberInput: Locator;
  readonly verifyAccountInput: Locator;
  readonly amountInput: Locator;
  readonly fromAccountSelect: Locator;
  readonly sendPaymentButton: Locator;
  readonly resultContainer: Locator;
  readonly resultPayeeName: Locator;
  readonly resultAmount: Locator;
  readonly resultFromAccountId: Locator;
  readonly accountMismatchError: Locator;
  readonly payeeNameError: Locator;
  readonly amountEmptyError: Locator;

  constructor(page: Page) {
    this.page = page;
    this.payeeNameInput = page.locator('input[name="payee.name"]');
    this.streetInput = page.locator('input[name="payee.address.street"]');
    this.cityInput = page.locator('input[name="payee.address.city"]');
    this.stateInput = page.locator('input[name="payee.address.state"]');
    this.zipCodeInput = page.locator('input[name="payee.address.zipCode"]');
    this.phoneInput = page.locator('input[name="payee.phoneNumber"]');
    this.accountNumberInput = page.locator('input[name="payee.accountNumber"]');
    this.verifyAccountInput = page.locator('input[name="verifyAccount"]');
    this.amountInput = page.locator('input[name="amount"]');
    this.fromAccountSelect = page.locator('select[name="fromAccountId"]');
    this.sendPaymentButton = page.locator('input[type="button"][value="Send Payment"]');
    this.resultContainer = page.locator('#billpayResult');
    this.resultPayeeName = page.locator('#billpayResult span#payeeName');
    this.resultAmount = page.locator('#billpayResult span#amount');
    this.resultFromAccountId = page.locator('#billpayResult span#fromAccountId');
    this.accountMismatchError = page.locator('#validationModel-verifyAccount-mismatch');
    this.payeeNameError = page.locator('#validationModel-name');
    this.amountEmptyError = page.locator('#validationModel-amount-empty');
  }

  async goto(): Promise<void> {
    await this.page.goto('billpay.htm', { waitUntil: 'domcontentloaded' });
  }

  async waitForAccountsLoaded(timeout: number = 15000): Promise<void> {
    await this.fromAccountSelect.waitFor({ state: 'visible', timeout });
    await this.page.waitForFunction(
      () => {
        const select = document.querySelector('select[name="fromAccountId"]') as HTMLSelectElement | null;
        return select !== null && select.options.length > 0;
      },
      null,
      { timeout }
    );
  }

  async submitPayment(
    data: BillPayData,
    verifyAccountOverride?: string,
    fromAccountId?: string
  ): Promise<BillPayResultUI> {
    await this.waitForAccountsLoaded();
    await this.payeeNameInput.fill(data.payeeName);
    await this.streetInput.fill(data.street);
    await this.cityInput.fill(data.city);
    await this.stateInput.fill(data.state);
    await this.zipCodeInput.fill(data.zipCode);
    await this.phoneInput.fill(data.phoneNumber);
    await this.accountNumberInput.fill(data.accountNumber);
    await this.verifyAccountInput.fill(
      verifyAccountOverride !== undefined ? verifyAccountOverride : data.accountNumber
    );
    await this.amountInput.fill(data.amount);

    if (fromAccountId) {
      await this.fromAccountSelect.selectOption(fromAccountId);
    }

    await this.sendPaymentButton.click();

    await this.resultContainer.waitFor({ state: 'visible', timeout: 15000 });

    return {
      payeeName: (await this.resultPayeeName.textContent())?.trim() || '',
      amount: (await this.resultAmount.textContent())?.trim() || '',
      fromAccountId: (await this.resultFromAccountId.textContent())?.trim() || '',
    };
  }

  async submitRaw(data: Partial<BillPayData>, verifyAccount?: string): Promise<void> {
    await this.waitForAccountsLoaded();
    if (data.payeeName !== undefined) await this.payeeNameInput.fill(data.payeeName);
    if (data.accountNumber !== undefined) await this.accountNumberInput.fill(data.accountNumber);
    if (verifyAccount !== undefined) await this.verifyAccountInput.fill(verifyAccount);
    if (data.amount !== undefined) await this.amountInput.fill(data.amount);
    await this.sendPaymentButton.click();
  }
}
