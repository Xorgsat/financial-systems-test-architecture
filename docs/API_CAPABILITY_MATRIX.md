# API Capability Matrix: ParaBank REST & Web Interfaces

## 1. Classification Taxonomy

In compliance with the Project Charter (Section 3.4), every investigated operation is formally categorized under one of six classifications based on empirical testing conducted on **2026-11-14**:

1. **Verified and usable**: Endpoint was directly executed against the target environment, confirmed responsive, and conforms to contract.
2. **Documented but not verified**: Defined in OpenAPI or documentation, but requires specific preconditions not evaluated during discovery.
3. **Accessible with limitations**: Responsive, but exhibits severe functional deviations (e.g. lack of overdraft checks, missing authentication, or payload format quirks).
4. **Not publicly available**: Fails with 404, 502, or network-level blocking on the public deployment.
5. **Requires a controlled local deployment**: Operational, but destructive to shared demo users (e.g., database reset operations).
6. **Not suitable for automated testing**: Unstable, non-deterministic, or dangerous to public infrastructure.

---

## 2. API Operations Matrix

| Endpoint Path | HTTP Method | Operation ID | Documented Parameters | Empirical Classification | Verification Date | Empirical Evidence & Architectural Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `/login/{username}/{password}` | `GET` | `login` | `username` (path), `password` (path) | **Accessible with limitations** | 2026-11-14 | Returns 200 with Customer JSON for valid credentials (`john/demo`); returns 400 plain text for invalid credentials. Limitation: Passes sensitive credentials in URL path without transport encryption guarantees at application layer. |
| `/customers/{customerId}` | `GET` | `getCustomer` | `customerId` (path) | **Accessible with limitations** | 2026-11-14 | Successfully retrieves Customer JSON. Limitation: No authentication required; permits unauthorized enumeration of PII (SSN, Address). |
| `/customers/{customerId}/accounts` | `GET` | `getAccounts` | `customerId` (path) | **Verified and usable** | 2026-11-14 | Returns JSON array of account objects (`id`, `customerId`, `type`, `balance`). Consistently responsive and usable for state assertions. |
| `/accounts/{accountId}` | `GET` | `getAccount` | `accountId` (path) | **Verified and usable** | 2026-11-14 | Returns single Account JSON. Independent read operation for account balance verification. Returns 400 when account does not exist. |
| `/createAccount` | `POST` | `createAccount` | `customerId` (query), `newAccountType` (query), `fromAccountId` (query) | **Verified and usable** | 2026-11-14 | Creates new Account (0=CHECKING, 1=SAVINGS) and automatically transfers $100 opening deposit from funding account. Returns 200 with created Account JSON. |
| `/transfer` | `POST` | `transfer` | `fromAccountId` (query), `toAccountId` (query), `amount` (query) | **Accessible with limitations** | 2026-11-14 | Transfers funds and creates audit transactions. Limitations: (1) Does not check balance, allowing overdrafts to negative balances; (2) Accepts negative and zero amounts; (3) Accepts identical from/to accounts; (4) Returns `application/xml` text rather than JSON. |
| `/billpay` | `POST` | `billPay` | `accountId` (query), `amount` (query), Body: `Payee` (JSON) | **Verified and usable** | 2026-11-14 | Debits source account and creates Bill Payment transaction. Returns JSON `BillPayResult`. |
| `/accounts/{accountId}/transactions` | `GET` | `getTransactions` | `accountId` (path) | **Verified and usable** | 2026-11-14 | Returns JSON array of transactions sorted chronologically. Essential for independent audit verification. |
| `/transactions/{transactionId}` | `GET` | `getTransaction` | `transactionId` (path) | **Verified and usable** | 2026-11-14 | Returns specific Transaction details JSON. |
| `/accounts/{accountId}/transactions/amount/{amount}` | `GET` | `getTransactionsByAmount` | `accountId` (path), `amount` (path) | **Verified and usable** | 2026-11-14 | Filters transactions by exact monetary amount. |
| `/accounts/{accountId}/transactions/onDate/{onDate}` | `GET` | `getTransactionsOnDate` | `accountId` (path), `onDate` (path) | **Documented but not verified** | 2026-11-14 | Date formatting sensitivity (`MM-dd-yyyy` vs epoch). To be verified in test suite. |
| `/accounts/{accountId}/transactions/fromDate/{from}/toDate/{to}` | `GET` | `getTransactionsByToFromDate` | `accountId` (path), `fromDate` (path), `toDate` (path) | **Documented but not verified** | 2026-11-14 | Date range filtering. |
| `/accounts/{accountId}/transactions/month/{month}/type/{type}` | `GET` | `getTransactionsByMonthAndType` | `accountId` (path), `month` (path), `type` (path) | **Documented but not verified** | 2026-11-14 | Month name and transaction type filtering. |
| `/deposit` | `POST` | `deposit` | `accountId` (query), `amount` (query) | **Verified and usable** | 2026-11-14 | Credits specified account with deposit amount. Useful for test data seeding. |
| `/withdraw` | `POST` | `withdraw` | `accountId` (query), `amount` (query) | **Verified and usable** | 2026-11-14 | Debits specified account. |
| `/requestLoan` | `POST` | `requestLoan` | `customerId` (query), `amount` (query), `downPayment` (query), `fromAccountId` (query) | **Verified and usable** | 2026-11-14 | Evaluates loan application and returns `LoanResponse` JSON. If approved, creates new LOAN account. |
| `/customers/update/{customerId}` | `POST` | `updateCustomer` | `customerId` (path), query params for customer fields | **Verified and usable** | 2026-11-14 | Updates customer profile fields. |
| `/cleanDB` | `POST` | `cleanDB` | None | **Requires a controlled local deployment** | 2026-11-14 | Wipes database tables. Calling this on the shared public demo causes catastrophic failure for all global concurrent users. Strictly prohibited on public demo. |
| `/initializeDB` | `POST` | `initializeDB` | None | **Requires a controlled local deployment** | 2026-11-14 | Resets database to factory demo state. Prohibited on shared public demo. |
| `/setParameter/{name}/{value}` | `POST` | `setParameter` | `name` (path), `value` (path) | **Requires a controlled local deployment** | 2026-11-14 | Modifies internal application parameters (e.g. loan provider threshold). May destabilize shared environment. |
| `/startupJmsListener` | `POST` | `startupJmsListener` | None | **Not suitable for automated testing** | 2026-11-14 | Toggles internal JMS listeners. No observable contract on public deployment. |
| `/shutdownJmsListener` | `POST` | `shutdownJmsListener` | None | **Not suitable for automated testing** | 2026-11-14 | Toggles internal JMS listeners. |
| `/positions/{positionId}` | `GET` | `getPosition` | `positionId` (path) | **Documented but not verified** | 2026-11-14 | Stock/investment portfolio feature. Secondary to core banking. |
| `/customers/{customerId}/positions` | `GET` | `getPositions` | `customerId` (path) | **Documented but not verified** | 2026-11-14 | Lists customer investment positions. |
| `/customers/{customerId}/buyPosition` | `POST` | `buyPosition` | `customerId` (path), query params | **Documented but not verified** | 2026-11-14 | Stock purchase transaction. |
| `/customers/{customerId}/sellPosition` | `POST` | `sellPosition` | `customerId` (path), query params | **Documented but not verified** | 2026-11-14 | Stock liquidation transaction. |

---

## 3. Web UI Application Endpoints (Spring MVC)

| Web Page Path | Purpose | Method | Session Requirement | Classification | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/register.htm` | Customer Registration Form & Submission | `GET`, `POST` | Cookie jar / Session required | **Verified and usable** | Form submission creates customer + default CHECKING account. |
| `/login.htm` | Form-based Login | `POST` | Sets `JSESSIONID` | **Verified and usable** | Authenticates user in web session. Redirects to `overview.htm`. |
| `/overview.htm` | Accounts Summary Table | `GET` | Session required | **Verified and usable** | Client AJAX renders table via `/services_proxy/bank/...`. |
| `/openaccount.htm` | Open New Account UI | `GET` | Session required | **Verified and usable** | AJAX triggers `/createAccount`. |
| `/transfer.htm` | Transfer Funds UI | `GET` | Session required | **Verified and usable** | AJAX triggers `/transfer`. Client-side validation for empty/invalid amount. |
| `/billpay.htm` | Bill Payment UI | `GET` | Session required | **Verified and usable** | Client-side validation for mandatory fields. Submits to `/billpay`. |
| `/activity.htm` | Account Activity Details | `GET` | Session required | **Verified and usable** | Takes `?id=X` query param, renders transaction history. |
| `/logout.htm` | Session Invalidation | `GET` | None | **Verified and usable** | Clears session attribute and redirects to login. |
