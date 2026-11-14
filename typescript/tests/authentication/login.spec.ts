import { test, expect } from '../../src/fixtures/baseFixture.js';
import { LoginPage } from '../../src/pages/LoginPage.js';
import { RegistrationPage } from '../../src/pages/RegistrationPage.js';
import { CustomerFactory } from '../../src/factories/customerFactory.js';

test.describe('Authentication Workflows', () => {
  test('authenticate successfully with newly registered customer credentials @smoke @auth', async ({ appPage }) => {
    // 1. Register clean customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('auth_user');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Log out
    const loginPage = new LoginPage(appPage);
    await loginPage.logout();

    // 3. Log in with registered credentials
    await loginPage.goto();
    await loginPage.login(customer.username, customer.password);

    // Assert authenticated overview screen reached
    await expect(appPage).toHaveURL(/.*overview\.htm/);
    const welcomeHeading = appPage.locator('p.smallText');
    await expect(welcomeHeading).toContainText(`Welcome ${customer.firstName} ${customer.lastName}`);
  });

  test('display error when logging in with invalid password @negative @auth', async ({ appPage }) => {
    const loginPage = new LoginPage(appPage);
    await loginPage.goto();
    await loginPage.login('john', 'incorrect_password_999');

    const errorMsg = await loginPage.getErrorMessage();
    expect(errorMsg.toLowerCase()).toContain('could not be verified');
  });

  test('display error when submitting empty credentials @negative @auth', async ({ appPage }) => {
    const loginPage = new LoginPage(appPage);
    await loginPage.goto();
    await loginPage.login('', '');

    const errorMsg = await loginPage.getErrorMessage();
    expect(errorMsg.toLowerCase()).toContain('enter a username and password');
  });
});
