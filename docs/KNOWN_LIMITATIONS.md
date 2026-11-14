# Known Application Limitations & Technical Debt

## 1. Domain & Business Logic Limitations

### 1.1 Unrestricted Overdraft (Negative Balances)
- **Description**: ParaBank allows transfers, withdrawals, and bill payments exceeding the current balance of the account.
- **Observed Behavior**: Transferring \$10,000 from an account with \$350 resulted in a resulting balance of `-$9650.00` without warning or error.
- **Banking Standard**: Production banking engines enforce strict available balance checks (`Balance - Holds - OverdraftLimit >= TransferAmount`) and reject transactions with HTTP 422 or domain-specific insufficient funds errors.

### 1.2 Acceptance of Negative and Zero Monetary Values
- **Description**: The API transfer endpoint accepts negative values (e.g., `amount=-50.00`) and zero values (`amount=0.00`).
- **Observed Behavior**: Submitting `amount=-50.00` debited the destination account and credited the source account. Submitting `amount=0.00` logged redundant zero-dollar transactions.
- **Banking Standard**: Banking APIs enforce strict positive monetary amounts ($A > 0.00$) at both the schema/API gateway level and the domain model level.

### 1.3 Self-Transfer (Same Source and Destination Account)
- **Description**: The application accepts `fromAccountId == toAccountId`.
- **Observed Behavior**: System executes the request, debiting and crediting the same account, producing two audit entries.

### 1.4 Missing Idempotency & Deduplication
- **Description**: ParaBank does not implement `Idempotency-Key` or `X-Request-ID` request headers.
- **Observed Behavior**: Rapid duplicate requests execute multiple times, causing repeated debits.

---

## 2. Security & Session Limitations

### 2.1 Unauthenticated REST Service Layer
- **Description**: While the web UI enforces Spring MVC session checks, the underlying REST services at `/parabank/services/bank/*` accept all incoming HTTP requests without authentication.
- **Impact**: Any user can query balances, view SSNs, and move funds for any account if the account number is known or guessed.

### 2.2 Credentials in HTTP GET URL Path
- **Description**: `GET /services/bank/login/{username}/{password}` exposes passwords in request URIs, violating modern cryptographic and transport security standards.

---

## 3. Presentation Tier & Frontend Limitations

### 3.1 Duplicate DOM Element IDs
- **Description**: On `transfer.htm`, multiple error paragraphs share the exact same ID: `<p id="amount.errors" class="error">`.
- **Automation Impact**: Standard `#amount.errors` CSS selectors match multiple elements. Playwright tests must use index or text matching.

### 3.2 Asynchronous AJAX Table Population
- **Description**: JSP files render empty container elements (`<tbody></tbody>`) on initial page load, followed by jQuery AJAX calls to `/services_proxy/bank/*`.
- **Automation Impact**: Tests must use Playwright auto-waiting assertions (e.g. `expect(locator).toBeVisible()`) rather than evaluating static page contents.
