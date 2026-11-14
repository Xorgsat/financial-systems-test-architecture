import { Page, Locator } from '@playwright/test';

export interface ProfileData {
  firstName: string;
  lastName: string;
  street: string;
  city: string;
  state: string;
  zipCode: string;
  phoneNumber: string;
}

export class CustomerProfilePage {
  readonly page: Page;
  readonly firstNameInput: Locator;
  readonly lastNameInput: Locator;
  readonly streetInput: Locator;
  readonly cityInput: Locator;
  readonly stateInput: Locator;
  readonly zipCodeInput: Locator;
  readonly phoneInput: Locator;
  readonly updateProfileButton: Locator;
  readonly successMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.firstNameInput = page.locator('input[id="customer.firstName"]');
    this.lastNameInput = page.locator('input[id="customer.lastName"]');
    this.streetInput = page.locator('input[id="customer.address.street"]');
    this.cityInput = page.locator('input[id="customer.address.city"]');
    this.stateInput = page.locator('input[id="customer.address.state"]');
    this.zipCodeInput = page.locator('input[id="customer.address.zipCode"]');
    this.phoneInput = page.locator('input[id="customer.phoneNumber"]');
    this.updateProfileButton = page.locator('input[type="button"][value="Update Profile"]');
    this.successMessage = page.locator('#updateProfileResult h1.title');
  }

  async goto(): Promise<void> {
    await this.page.goto('updateprofile.htm', { waitUntil: 'domcontentloaded' });
  }

  async waitForProfileLoaded(timeout: number = 15000): Promise<void> {
    await this.firstNameInput.waitFor({ state: 'visible', timeout });
    // In ParaBank, updateprofile.htm loads customer data via AJAX, wait for firstName to have value
    await this.page.waitForFunction(
      () => {
        const input = document.querySelector('input[id="customer.firstName"]') as HTMLInputElement | null;
        return input !== null && input.value.trim().length > 0;
      },
      null,
      { timeout }
    );
  }

  async updateProfile(data: Partial<ProfileData>): Promise<void> {
    await this.waitForProfileLoaded();
    if (data.city) {
      await this.cityInput.fill(data.city);
    }
    if (data.phoneNumber) {
      await this.phoneInput.fill(data.phoneNumber);
    }
    await this.updateProfileButton.click();
  }

  async isUpdateSuccessful(): Promise<boolean> {
    try {
      await this.successMessage.waitFor({ state: 'visible', timeout: 10000 });
      const text = await this.successMessage.textContent();
      return text?.includes('Profile Updated') || false;
    } catch {
      return false;
    }
  }
}
