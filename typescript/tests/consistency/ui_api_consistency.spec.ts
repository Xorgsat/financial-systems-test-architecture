import { test, expect } from '../../src/fixtures/baseFixture.js';
import { RegistrationPage } from '../../src/pages/RegistrationPage.js';
import { OpenAccountPage } from '../../src/pages/OpenAccountPage.js';
import { AccountsOverviewPage } from '../../src/pages/AccountsOverviewPage.js';
import { TransferPage } from '../../src/pages/TransferPage.js';
import { CustomerFactory } from '../../src/factories/customerFactory.js';
import * as fs from 'fs';
import * as path from 'path';

test.describe('UI/API Consistency Pipeline Integration', () => {
  test('execute browser transfer and export execution artifact for API reconciliation @consistency', async ({
    appPage,
  }) => {
    // 1. Register customer
    const registrationPage = new RegistrationPage(appPage);
    await registrationPage.goto();
    const customer = CustomerFactory.createUniqueCustomer('con');
    await registrationPage.registerCustomer(customer);
    expect(await registrationPage.isRegistrationSuccessful(customer.username)).toBe(true);

    // 2. Open savings account
    const openAccountPage = new OpenAccountPage(appPage);
    await openAccountPage.goto();
    const savingsAccountId = await openAccountPage.openAccount('SAVINGS');

    // 3. Read checking account ID from overview
    const overviewPage = new AccountsOverviewPage(appPage);
    await overviewPage.goto();
    const beforeRows = await overviewPage.getAccountRows();
    const checkingAccount = beforeRows.find((r) => r.accountId !== savingsAccountId)!;

    // 4. Perform Transfer of $15.50
    const TRANSFER_AMOUNT = '15.50';
    const transferPage = new TransferPage(appPage);
    await transferPage.goto();
    await transferPage.transferFunds(TRANSFER_AMOUNT, checkingAccount.accountId, savingsAccountId);

    // 5. Serialize Run Context Artifact for Python Reconciler
    const executionContext = {
      executionId: `exec_${Date.now()}`,
      username: customer.username,
      sourceAccountId: parseInt(checkingAccount.accountId, 10),
      destinationAccountId: parseInt(savingsAccountId, 10),
      transferredAmount: TRANSFER_AMOUNT,
      sourceBalanceBefore: (checkingAccount.balanceCents / 100).toFixed(2),
      timestamp: new Date().toISOString(),
    };

    const exchangeDir = path.resolve(process.cwd(), '../test-data/exchange');
    fs.mkdirSync(exchangeDir, { recursive: true });
    const artifactPath = path.join(exchangeDir, 'ui_transfer_latest.json');
    fs.writeFileSync(artifactPath, JSON.stringify(executionContext, null, 2), 'utf-8');

    expect(fs.existsSync(artifactPath)).toBe(true);
  });
});
