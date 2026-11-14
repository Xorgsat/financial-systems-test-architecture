# Financial Systems Quality & Security Risk Register

## 1. Risk Evaluation Framework

Risks are evaluated using a standard financial risk matrix:
- **Severity**: Low (1), Medium (2), High (3), Critical (4)
- **Likelihood**: Rare (1), Unlikely (2), Possible (3), Likely (4)
- **Risk Score**: $\text{Severity} \times \text{Likelihood}$ (1–16)

```mermaid
quadrantChart
    title Risk Priority Matrix
    x-axis Low Likelihood --> High Likelihood
    y-axis Low Severity --> High Severity
    quadrant-1 Immediate Mitigation
    quadrant-2 High Priority
    quadrant-3 Low Priority
    quadrant-4 Active Monitoring
    "RSK-01 Overdraft Exploitation": [0.95, 0.9]
    "RSK-02 Negative Amount Inversion": [0.95, 0.85]
    "RSK-05 Unauthenticated REST API": [0.95, 0.95]
    "RSK-06 Duplicate Submission / Lack of Idempotency": [0.8, 0.8]
    "RSK-07 Shared Demo Environment Reset": [0.85, 0.7]
    "RSK-08 Floating-Point Arithmetic Corruption": [0.4, 0.85]
    "RSK-09 Blind Mutation Retry Storm": [0.6, 0.75]
    "RSK-04 Same-Account Circular Transfer": [0.7, 0.4]
    "RSK-03 Spurious Zero-Dollar Ledger Entries": [0.8, 0.3]
    "RSK-10 UI Asynchronous Rendering Race": [0.8, 0.5]
    "RSK-11 Cloudflare WAF Rate Limiting": [0.85, 0.75]
```

---

## 2. Comprehensive Risk Register

| Risk ID | Category | Title & Vulnerability Description | Inherent Severity | Inherent Likelihood | Inherent Score | Mitigation & Engineering Controls | Residual Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RSK-01** | Financial Integrity | **Unrestricted Overdraft / Negative Balance**: System allows arbitrary transfers and withdrawals exceeding available balance, resulting in uncollateralized negative balances. | **Critical (4)** | **Likely (4)** | **16 (Red)** | Automated boundary tests assert whether overdraft is rejected or accepted; document as known application limitation; implement strict balance validation in Controlled Simulator. | **4 (Low)** in Framework |
| **RSK-02** | Financial Integrity | **Transfer Subversion via Negative Amounts**: Passing negative values (e.g. `$-50.00`) to `/transfer` inverses the debit/credit relationship, effectively crediting the sender and debiting the recipient without consent. | **Critical (4)** | **Likely (4)** | **16 (Red)** | Input validation test suite explicitly evaluates negative amounts; mark test as detecting architectural defect; require positive validation in Controlled Simulator. | **4 (Low)** in Framework |
| **RSK-03** | Audit / Ledger | **Spurious Zero-Dollar Transactions**: Transferring `$0.00` succeeds and logs superfluous debit/credit audit entries, cluttering transaction history and ledger storage. | **Low (1)** | **Likely (4)** | **4 (Yellow)** | Automated test evaluates zero-dollar transfers; records finding in capability report. | **2 (Low)** |
| **RSK-04** | Business Logic | **Same-Account Circular Transfer**: System allows `fromAccountId == toAccountId`, executing redundant self-transfers that pollute audit logs. | **Medium (2)** | **Likely (4)** | **8 (Yellow)** | Negative test validates application response when source equals destination; documented in test report. | **2 (Low)** |
| **RSK-05** | Security / Auth | **Unauthenticated REST API / PII Exposure**: All `/services/bank/*` endpoints are unauthenticated. Any caller can harvest customer names, SSNs, addresses, and drain account balances by ID enumeration. | **Critical (4)** | **Likely (4)** | **16 (Red)** | Security boundary tests explicitly verify lack of authorization; framework never exposes real customer PII; test suites use synthetic test-data factories. | **4 (Low)** |
| **RSK-06** | Concurrency / Data | **Duplicate Submission / Missing Idempotency**: System lacks idempotency keys. Network timeouts or duplicate clicks trigger double-debiting of customer funds. | **High (3)** | **Likely (4)** | **12 (Red)** | Framework builds duplicate submission test harnesses; verifies behavior on public demo; builds strict idempotency key store in Controlled Simulator. | **3 (Low)** |
| **RSK-07** | Test Operations | **Shared Demo Data Contention & External Resets**: External actors can execute `/cleanDB` or mutate shared demo accounts (`john`), causing cascading test failures. | **High (3)** | **Likely (4)** | **12 (Red)** | Dynamic customer generation for every test run; test retry logic only for network flakes (never mutations); Controlled Simulator for guaranteed offline runs. | **3 (Low)** |
| **RSK-08** | Financial Accuracy | **Floating-Point Arithmetic Inaccuracy**: Using standard binary floats (`0.1 + 0.2 != 0.3`) causes precision drift in balance calculations and reconciliation failures. | **High (3)** | **Possible (2)** | **6 (Yellow)** | Framework strictly mandates Python `Decimal` with `ROUND_HALF_EVEN` and TypeScript integer minor units (cents) or precise arithmetic. Zero float equality allowed. | **1 (Low)** |
| **RSK-09** | Reliability | **Blind Mutation Retries Upon Timeout**: Client blindly retrying a timed-out `/transfer` can cause catastrophic multiple debits if the original request succeeded at the server. | **High (3)** | **Possible (3)** | **9 (Yellow)** | Framework architecture enforces: NEVER retry mutations blindly. Upon timeout, issue an independent read query to verify balance state before proceeding. | **2 (Low)** |
| **RSK-10** | UI Automation | **Asynchronous AJAX Rendering Race Conditions**: JSP markup renders empty tables before AJAX populates rows, leading to flaky element assertions. | **Medium (2)** | **Likely (4)** | **8 (Yellow)** | Playwright web-first assertions with condition-based auto-waits; avoid arbitrary sleep timers. | **2 (Low)** |
| **RSK-11** | Infrastructure | **Cloudflare WAF Rate Limiting (Error 1015 / HTTP 429)**: High-burst automated test execution against the shared public cloud deployment triggers Cloudflare WAF rate limiting, pausing test traffic. | **Medium (2)** | **Likely (4)** | **8 (Yellow)** | Base client detects HTTP 429 and logs `Retry-After`; test architecture supports containerized local deployment target (`parasoft/parabank`) for high-frequency CI pipelines. | **2 (Low)** |
