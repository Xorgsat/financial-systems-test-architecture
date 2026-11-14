import { test as base, expect, Page } from '@playwright/test';
import { config } from '../config/environment.js';

export interface TestFixtures {
  appPage: Page;
}

export const test = base.extend<TestFixtures>({
  appPage: async ({ page }, use) => {
    // Navigate to base URL before test
    await page.goto(config.baseUrl, { waitUntil: 'domcontentloaded' });
    await use(page);
  },
});

export { expect };
