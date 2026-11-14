import { test, expect } from '../../src/fixtures/baseFixture.js';
import { RegistrationPage } from '../../src/pages/RegistrationPage.js';
import { AccountsOverviewPage } from '../../src/pages/AccountsOverviewPage.js';
import { BillPayPage, BillPayData } from '../../src/pages/BillPayPage.js';
import { CustomerFactory } from '../../src/factories/customerFactory.js';
import { Money } from '../../src/utilities/money.js';

test.describe('Bill Payment Workflows & Financial State', () => {
  test('submit valid bill payment and verify resulting balance debit @smoke @billpay', async ({ appPage }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('bil');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Read starting balance from Accounts Overview
    const overviewPage = new AccountsOverviewPage(appPage);
    await overviewPage.goto();
    const beforeRows = await overviewPage.getAccountRows();
    const payerAccount = beforeRows[0];
    const payerBalanceBefore = payerAccount.balanceCents;

    // 3. Submit Bill Payment
    const PAYMENT_AMOUNT_STR = '35.00';
    const PAYMENT_CENTS = Money.toCents(PAYMENT_AMOUNT_STR);

    const billPayData: BillPayData = {
      payeeName: 'Metropolitan Water District',
      street: '789 Utility Road',
      city: 'Metropolis',
      state: 'NY',
      zipCode: '10001',
      phoneNumber: '212-555-0199',
      accountNumber: '987654321',
      amount: PAYMENT_AMOUNT_STR,
    };

    const billPayPage = new BillPayPage(appPage);
    await billPayPage.goto();
    const result = await billPayPage.submitPayment(billPayData, billPayData.accountNumber, payerAccount.accountId);

    expect(result.payeeName).toBe(billPayData.payeeName);
    expect(result.amount).toBe(`$${PAYMENT_AMOUNT_STR}`);
    expect(result.fromAccountId).toBe(payerAccount.accountId);

    // 4. Independent read verification via Accounts Overview
    await overviewPage.goto();
    const afterRows = await overviewPage.getAccountRows();
    const payerAccountAfter = afterRows.find((r) => r.accountId === payerAccount.accountId)!;

    // Strict balance assertion
    expect(payerAccountAfter.balanceCents).toBe(payerBalanceBefore - PAYMENT_CENTS);
  });

  test('display error when verify account number does not match @negative @billpay', async ({ appPage }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('bme');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Submit mismatched account numbers
    const billPayPage = new BillPayPage(appPage);
    await billPayPage.goto();

    await billPayPage.submitRaw(
      {
        payeeName: 'Acme Gas Company',
        accountNumber: '111222',
        amount: '20.00',
      },
      '999888' // Mismatched verify account number
    );

    await expect(billPayPage.accountMismatchError).toBeVisible();
  });
});
