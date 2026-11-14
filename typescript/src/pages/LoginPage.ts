import { Page, Locator } from '@playwright/test';

export class LoginPage {
  readonly page: Page;
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly loginButton: Locator;
  readonly errorMessage: Locator;
  readonly registerLink: Locator;
  readonly logoutLink: Locator;

  constructor(page: Page) {
    this.page = page;
    this.usernameInput = page.locator('input[name="username"]');
    this.passwordInput = page.locator('input[name="password"]');
    this.loginButton = page.locator('input[type="submit"][value="Log In"]');
    this.errorMessage = page.locator('p.error');
    this.registerLink = page.getByRole('link', { name: 'Register' });
    this.logoutLink = page.getByRole('link', { name: 'Log Out' });
  }

  async goto(): Promise<void> {
    await this.page.goto('index.htm', { waitUntil: 'domcontentloaded' });
  }

  async login(username: string, password: string): Promise<void> {
    await this.usernameInput.fill(username);
    await this.passwordInput.fill(password);
    await this.loginButton.click();
  }

  async clickRegister(): Promise<void> {
    await this.registerLink.click();
  }

  async logout(): Promise<void> {
    if (await this.logoutLink.isVisible()) {
      await this.logoutLink.click();
    }
  }

  async getErrorMessage(): Promise<string> {
    await this.errorMessage.waitFor({ state: 'visible', timeout: 5000 });
    return (await this.errorMessage.textContent()) || '';
  }

  async isCustomerLoginVisible(): Promise<boolean> {
    return await this.usernameInput.isVisible();
  }
}
