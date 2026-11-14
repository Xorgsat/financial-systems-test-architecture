import { test, expect } from '../../src/fixtures/baseFixture.js';
import { RegistrationPage } from '../../src/pages/RegistrationPage.js';
import { OpenAccountPage } from '../../src/pages/OpenAccountPage.js';
import { AccountsOverviewPage } from '../../src/pages/AccountsOverviewPage.js';
import { TransferPage } from '../../src/pages/TransferPage.js';
import { CustomerFactory } from '../../src/factories/customerFactory.js';
import { Money } from '../../src/utilities/money.js';

test.describe('Fund Transfer Workflows & Financial Invariants', () => {
  test('execute inter-account transfer and independently verify conservation of value @smoke @transfer', async ({
    appPage,
  }) => {
    // 1. Register clean customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('txf');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Open secondary SAVINGS account so we have 2 distinct accounts
    const openAccountPage = new OpenAccountPage(appPage);
    await openAccountPage.goto();
    const savingsAccountId = await openAccountPage.openAccount('SAVINGS');

    // 3. Inspect before-state in Accounts Overview
    const overviewPage = new AccountsOverviewPage(appPage);
    await overviewPage.goto();
    const beforeRows = await overviewPage.getAccountRows();
    expect(beforeRows.length).toBe(2);

    const checkingBefore = beforeRows.find((r) => r.accountId !== savingsAccountId)!;
    const savingsBefore = beforeRows.find((r) => r.accountId === savingsAccountId)!;

    const checkingCentsBefore = checkingBefore.balanceCents;
    const savingsCentsBefore = savingsBefore.balanceCents;
    const totalCentsBefore = checkingCentsBefore + savingsCentsBefore;

    // 4. Perform Transfer of $25.00 from Checking to Savings
    const TRANSFER_AMOUNT_STR = '25.00';
    const TRANSFER_CENTS = Money.toCents(TRANSFER_AMOUNT_STR);

    const transferPage = new TransferPage(appPage);
    await transferPage.goto();
    const result = await transferPage.transferFunds(
      TRANSFER_AMOUNT_STR,
      checkingBefore.accountId,
      savingsBefore.accountId
    );

    // Assert UI confirmation banner
    expect(result.amountResultText).toBe(`$${TRANSFER_AMOUNT_STR}`);
    expect(result.fromAccountIdResultText).toBe(checkingBefore.accountId);
    expect(result.toAccountIdResultText).toBe(savingsBefore.accountId);

    // 5. Independent read verification via Accounts Overview
    await overviewPage.goto();
    const afterRows = await overviewPage.getAccountRows();

    const checkingAfter = afterRows.find((r) => r.accountId === checkingBefore.accountId)!;
    const savingsAfter = afterRows.find((r) => r.accountId === savingsBefore.accountId)!;

    // Strict invariant assertions
    expect(checkingAfter.balanceCents).toBe(checkingCentsBefore - TRANSFER_CENTS);
    expect(savingsAfter.balanceCents).toBe(savingsCentsBefore + TRANSFER_CENTS);
    expect(checkingAfter.balanceCents + savingsAfter.balanceCents).toBe(totalCentsBefore);
  });

  test('display error when submitting empty transfer amount @negative @transfer', async ({
    appPage,
  }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('txe');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Submit empty amount on transfer form
    // Note: Due to architectural limitation in ParaBank, transferForm lacks client validation,
    // sending empty amount to backend which returns HTTP 500 displaying #showError.
    const transferPage = new TransferPage(appPage);
    await transferPage.goto();
    await transferPage.submitRawAmount('');

    await expect(transferPage.serverErrorContainer).toBeVisible({ timeout: 10000 });
    const errorText = await transferPage.serverErrorMessage.textContent();
    expect(errorText).toContain('An internal error has occurred and has been logged.');
  });
});
