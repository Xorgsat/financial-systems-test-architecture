import { test, expect } from '../../src/fixtures/baseFixture.js';

test.describe('Portal Availability & Smoke Checks', () => {
  test('verify home page availability and brand elements @smoke', async ({ appPage }) => {
    // Assert page title
    await expect(appPage).toHaveTitle(/ParaBank/);

    // Assert main logo and caption
    const logo = appPage.locator('img.logo');
    await expect(logo).toBeVisible();

    const caption = appPage.locator('p.caption');
    await expect(caption).toHaveText('Experience the difference');

    // Assert Customer Login panel presence
    const loginHeader = appPage.getByRole('heading', { name: 'Customer Login' });
    await expect(loginHeader).toBeVisible();

    const usernameInput = appPage.locator('input[name="username"]');
    const passwordInput = appPage.locator('input[name="password"]');
    const loginButton = appPage.locator('input[type="submit"][value="Log In"]');

    await expect(usernameInput).toBeVisible();
    await expect(passwordInput).toBeVisible();
    await expect(loginButton).toBeVisible();
  });
});
