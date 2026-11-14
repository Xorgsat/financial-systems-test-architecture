import { test, expect } from '../../src/fixtures/baseFixture.js';
import { RegistrationPage } from '../../src/pages/RegistrationPage.js';
import { CustomerFactory } from '../../src/factories/customerFactory.js';

test.describe('Customer Registration Workflows', () => {
  test('register new customer successfully with dynamic data @smoke @registration', async ({ appPage }) => {
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();

    const customer = CustomerFactory.createUniqueCustomer('reg_user');
    await registrationPage.registerCustomer(customer);

    const isSuccess = await registrationPage.isRegistrationSuccessful(customer.username);
    expect(isSuccess).toBe(true);

    const message = await registrationPage.successMessage.textContent();
    expect(message).toContain('Your account was created successfully. You are now logged in.');
  });

  test('reject registration when password confirmation does not match @negative @registration', async ({ appPage }) => {
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();

    const customer = CustomerFactory.createUniqueCustomer('mismatch_user');
    await registrationPage.registerCustomer(customer, 'DifferentPassword456!');

    const error = await registrationPage.getRepeatedPasswordError();
    expect(error.toLowerCase()).toContain('passwords did not match');
  });

  test('reject registration when username already exists @negative @registration', async ({ appPage }) => {
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();

    // Register initial customer
    const customer = CustomerFactory.createUniqueCustomer('duplicate_user');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // Attempt second registration with same username
    await registrationPage.goto();
    const duplicateCustomer = { ...CustomerFactory.createUniqueCustomer('other_user'), username: customer.username };
    await registrationPage.registerCustomer(duplicateCustomer);

    const error = await registrationPage.getUsernameError();
    expect(error.toLowerCase()).toContain('already exists');
  });
});
