import { Page, Locator } from '@playwright/test';
import { CustomerData } from '../factories/customerFactory.js';

export class RegistrationPage {
  readonly page: Page;
  readonly firstNameInput: Locator;
  readonly lastNameInput: Locator;
  readonly streetInput: Locator;
  readonly cityInput: Locator;
  readonly stateInput: Locator;
  readonly zipCodeInput: Locator;
  readonly phoneInput: Locator;
  readonly ssnInput: Locator;
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly repeatedPasswordInput: Locator;
  readonly registerButton: Locator;
  readonly successTitle: Locator;
  readonly successMessage: Locator;
  readonly usernameError: Locator;
  readonly passwordError: Locator;
  readonly repeatedPasswordError: Locator;

  constructor(page: Page) {
    this.page = page;
    this.firstNameInput = page.locator('input[id="customer.firstName"]');
    this.lastNameInput = page.locator('input[id="customer.lastName"]');
    this.streetInput = page.locator('input[id="customer.address.street"]');
    this.cityInput = page.locator('input[id="customer.address.city"]');
    this.stateInput = page.locator('input[id="customer.address.state"]');
    this.zipCodeInput = page.locator('input[id="customer.address.zipCode"]');
    this.phoneInput = page.locator('input[id="customer.phoneNumber"]');
    this.ssnInput = page.locator('input[id="customer.ssn"]');
    this.usernameInput = page.locator('input[id="customer.username"]');
    this.passwordInput = page.locator('input[id="customer.password"]');
    this.repeatedPasswordInput = page.locator('input[id="repeatedPassword"]');
    this.registerButton = page.locator('input[type="submit"][value="Register"]');
    this.successTitle = page.locator('h1.title');
    this.successMessage = page.locator('div#rightPanel p');
    this.usernameError = page.locator('span[id="customer.username.errors"]');
    this.passwordError = page.locator('span[id="customer.password.errors"]');
    this.repeatedPasswordError = page.locator('span[id="repeatedPassword.errors"]');
  }

  async goto(): Promise<void> {
    await this.page.goto('register.htm', { waitUntil: 'domcontentloaded' });
  }

  async registerCustomer(customer: CustomerData, confirmPassword?: string): Promise<void> {
    await this.firstNameInput.fill(customer.firstName);
    await this.lastNameInput.fill(customer.lastName);
    await this.streetInput.fill(customer.street);
    await this.cityInput.fill(customer.city);
    await this.stateInput.fill(customer.state);
    await this.zipCodeInput.fill(customer.zipCode);
    await this.phoneInput.fill(customer.phoneNumber);
    await this.ssnInput.fill(customer.ssn);
    await this.usernameInput.fill(customer.username);
    await this.passwordInput.fill(customer.password);
    await this.repeatedPasswordInput.fill(confirmPassword !== undefined ? confirmPassword : customer.password);
    await this.registerButton.click();
  }

  async isRegistrationSuccessful(expectedUsername: string): Promise<boolean> {
    try {
      const welcomeHeading = this.page.getByRole('heading', { name: new RegExp(`Welcome\\s+${expectedUsername}`, 'i') });
      await welcomeHeading.waitFor({ state: 'visible', timeout: 15000 });
      return true;
    } catch {
      return false;
    }
  }

  async getUsernameError(): Promise<string> {
    if (await this.usernameError.isVisible()) {
      return (await this.usernameError.textContent()) || '';
    }
    return '';
  }

  async getRepeatedPasswordError(): Promise<string> {
    if (await this.repeatedPasswordError.isVisible()) {
      return (await this.repeatedPasswordError.textContent()) || '';
    }
    return '';
  }
}
