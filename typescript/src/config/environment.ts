/**
 * Environment configuration loader for TypeScript / Playwright test suite.
 */
import * as dotenv from 'dotenv';
import * as path from 'path';

// Load .env from root or local
dotenv.config({ path: path.resolve(__dirname, '../../../.env') });
dotenv.config({ path: path.resolve(__dirname, '../../.env') });

const rawBaseUrl = process.env.BASE_URL || 'https://parabank.parasoft.com/parabank';

export const config = {
  baseUrl: rawBaseUrl.replace(/\/+$/, '') + '/',
  apiBaseUrl: process.env.API_BASE_URL || 'https://parabank.parasoft.com/parabank/services/bank',
  testEnv: process.env.TEST_ENV || 'demo',
  demoUsername: process.env.DEMO_USERNAME || 'john',
  demoPassword: process.env.DEMO_PASSWORD || 'demo',
  headless: process.env.HEADLESS !== 'false',
  timeoutMs: parseInt(process.env.BROWSER_TIMEOUT_MS || '30000', 10),
  ci: process.env.CI === 'true',
};
