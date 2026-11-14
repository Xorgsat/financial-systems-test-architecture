# Test Strategy: Banking Quality Engineering

## 1. Strategy Overview

This strategy outlines the holistic quality engineering approach for the Banking Application Quality Engineering Framework. It balances realistic UI customer journeys with rigorous, decimal-safe API invariant validation.

```mermaid
pie title Test Suite Distribution & Responsibility
    "Playwright UI Journeys" : 30
    "Python API Invariant & State Tests" : 40
    "Python Negative & Boundary Tests" : 15
    "Controlled Simulator ACID & Concurrency" : 15
```

---

## 2. Test Levels & Pyramid Alignment

### Level 1: API Contract & Schema Verification (Python)
- **Target**: Published OpenAPI 3.0 specification at `/services/bank/openapi.yaml`.
- **Scope**: Status codes, content types, required JSON fields, parameter handling.
- **Markers**: `@pytest.mark.contract`

### Level 2: Financial Mutation & Invariant Verification (Python)
- **Target**: Transfers, Account Openings, Bill Payments, Deposits, Withdrawals.
- **Scope**: Before-and-after state inspections, conservation of value, audit log persistence, decimal arithmetic.
- **Markers**: `@pytest.mark.transaction`

### Level 3: Boundary & Negative Robustness (Python & TypeScript)
- **Target**: Zero amounts, negative numbers, non-numeric values, excessive decimals, SQL injection strings, oversized strings, non-existent account IDs.
- **Scope**: Graceful error handling, application stability, preventing silent corruption.
- **Markers**: `@pytest.mark.negative`, `@pytest.mark.boundary`

### Level 4: End-to-End User Journeys (Playwright TypeScript)
- **Target**: Web user interface (`*.htm`).
- **Scope**: Registration -> Login -> Open Account -> Transfer Funds -> Pay Bill -> Check Activity -> Logout.
- **Execution**: Headless browser automation with auto-waiting, screenshots, and failure traces.

### Level 5: UI/API Cross-Verification (Consistency)
- **Target**: Reconcile UI displayed values against independent REST API responses.
- **Mechanism**: File-based run context exchange between Playwright and pytest.

### Level 6: Controlled System Guarantees (Simulator)
- **Target**: Local embedded banking engine.
- **Scope**: ACID transaction rollback, thread-safe concurrent transfers, duplicate request deduplication with idempotency keys.
- **Markers**: `@pytest.mark.controlled`

---

## 3. Test Execution Profiles & Pyramid

| Profile Name | Target Environment | Test Suites Included | Execution Frequency | Execution Time |
| :--- | :--- | :--- | :--- | :--- |
| **Smoke** | Public Demo | Basic API connectivity, UI login, account query | On Every Git Push / PR | < 1 minute |
| **Regression** | Public Demo | All API Invariants, UI Customer Journeys, Boundaries | Nightly & Pre-Release | ~ 3–5 minutes |
| **Controlled** | Local Python Engine | Concurrency, ACID Rollback, Idempotency, Race Conditions | Pull Requests & CI | < 30 seconds |

---

## 4. Test Triage & Failure Decision Tree

```mermaid
flowchart TD
    FAIL[Test Failure Detected] --> CHK_ENV{Is Public Demo Responding?}
    CHK_ENV -->|No / 5xx Cloudflare| ENV_ERR[Environment Flake / Demo Outage: Skip retry, log incident]
    CHK_ENV -->|Yes / Responsive| CHK_TYPE{Failure Type?}
    CHK_TYPE -->|UI Element Missing| UI_FAIL[Inspect Playwright Trace / Check if AJAX timed out]
    CHK_TYPE -->|Invariant Failed| INV_FAIL[CRITICAL DEFECT: Value conservation breached, file incident report]
    CHK_TYPE -->|Known Limitation| KL_PASS[Documented Behavioral Gap: Verify expected limitation]
```
