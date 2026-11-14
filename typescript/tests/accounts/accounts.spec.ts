import { test, expect } from '../../src/fixtures/baseFixture.js';
import { RegistrationPage } from '../../src/pages/RegistrationPage.js';
import { AccountsOverviewPage } from '../../src/pages/AccountsOverviewPage.js';
import { OpenAccountPage } from '../../src/pages/OpenAccountPage.js';
import { AccountActivityPage } from '../../src/pages/AccountActivityPage.js';
import { CustomerFactory } from '../../src/factories/customerFactory.js';

test.describe('Account Management Workflows', () => {
  test('view initial accounts overview for freshly registered customer @smoke @account', async ({ appPage }) => {
    // 1. Register clean customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('acc');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Navigate to Accounts Overview
    const overviewPage = new AccountsOverviewPage(appPage);
    await overviewPage.goto();

    const accountRows = await overviewPage.getAccountRows();
    expect(accountRows.length).toBeGreaterThanOrEqual(1);

    const initialAccount = accountRows[0];
    expect(parseInt(initialAccount.accountId, 10)).toBeGreaterThan(0);
    expect(initialAccount.balanceCents).toBeGreaterThan(0);
  });

  test('open a new savings account with initial funding deposit @account', async ({ appPage }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('opn');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Navigate to Open New Account
    const openAccountPage = new OpenAccountPage(appPage);
    await openAccountPage.goto();

    const newAccountId = await openAccountPage.openAccount('SAVINGS');
    expect(newAccountId).not.toBe('');
    expect(parseInt(newAccountId, 10)).toBeGreaterThan(0);

    // 3. Verify that Accounts Overview now lists both accounts
    const overviewPage = new AccountsOverviewPage(appPage);
    await overviewPage.goto();
    const rows = await overviewPage.getAccountRows();
    expect(rows.length).toBeGreaterThanOrEqual(2);

    const createdRow = rows.find((r) => r.accountId === newAccountId);
    expect(createdRow).toBeDefined();
    // Default initial deposit for new account is $100.00
    expect(createdRow?.balanceCents).toBe(10000); // 100.00 in cents
  });

  test('inspect account activity and details from overview selection @account', async ({ appPage }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('act');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Overview page
    const overviewPage = new AccountsOverviewPage(appPage);
    await overviewPage.goto();
    const rows = await overviewPage.getAccountRows();
    const targetAccountId = rows[0].accountId;

    // 3. Click account link to open activity
    await overviewPage.clickAccount(targetAccountId);

    const activityPage = new AccountActivityPage(appPage);
    const details = await activityPage.getAccountDetails();
    expect(details.accountId).toBe(targetAccountId);
    expect(details.accountType).toBe('CHECKING');
  });
});
