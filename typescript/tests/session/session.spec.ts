import { test, expect } from '../../src/fixtures/baseFixture.js';
import { LoginPage } from '../../src/pages/LoginPage.js';
import { RegistrationPage } from '../../src/pages/RegistrationPage.js';
import { CustomerFactory } from '../../src/factories/customerFactory.js';

test.describe('Session Management & State Lifecycle', () => {
  test('terminate session on logout and deny unauthenticated access to overview @session', async ({ appPage }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('sess_user');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Perform logout
    const loginPage = new LoginPage(appPage);
    await loginPage.logout();

    // 3. Attempt direct access to overview.htm
    await appPage.goto('overview.htm', { waitUntil: 'domcontentloaded' });

    // Assert login panel is presented and user is not authenticated
    const isLoginVisible = await loginPage.isCustomerLoginVisible();
    expect(isLoginVisible).toBe(true);
  });

  test('maintain active session across banking menu navigation @session', async ({ appPage }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('nav_user');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Navigate to Open New Account
    await appPage.getByRole('link', { name: 'Open New Account' }).click();
    await expect(appPage).toHaveURL(/.*openaccount\.htm/);
    await expect(appPage.getByRole('heading', { name: 'Open New Account' })).toBeVisible();

    // 3. Navigate to Transfer Funds
    await appPage.getByRole('link', { name: 'Transfer Funds' }).click();
    await expect(appPage).toHaveURL(/.*transfer\.htm/);
    await expect(appPage.getByRole('heading', { name: 'Transfer Funds' })).toBeVisible();

    // 4. Navigate back to Accounts Overview
    await appPage.getByRole('link', { name: 'Accounts Overview' }).click();
    await expect(appPage).toHaveURL(/.*overview\.htm/);
    await expect(appPage.locator('p.smallText')).toContainText(`Welcome ${customer.firstName}`);
  });
});
