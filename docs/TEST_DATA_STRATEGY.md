# Test Data Strategy: Lifecycle & Isolation in Multi-Tenant Environments

## 1. Challenge of Shared Public Infrastructure

The public ParaBank demo (`https://parabank.parasoft.com/parabank/`) is an unpartitioned, shared multi-tenant environment accessed concurrently by QA engineers, automated scanners, and students worldwide.

### Critical Anti-Patterns Avoided:
1. **Relying on Seed Accounts (`john` / `12212`)**: Because global actors continuously transfer funds out of `john`'s accounts, its balance fluctuates wildly and is frequently negative (e.g. `-$2375.00`). Asserting static balances on `john` causes immediate flakiness.
2. **Calling `/cleanDB` or `/initializeDB` for Teardown**: Executing database resets drops tables for all global users simultaneously. This is unethical and strictly prohibited.

---

## 2. Dynamic Ephemeral Data Lifecycle

To achieve 100% test isolation without requiring database resets, the framework implements a **Dynamic Ephemeral Data Factory Pattern**:

```mermaid
sequenceDiagram
    autonumber
    participant Test as Test Case
    participant Factory as Test Data Factory
    participant App as ParaBank Application
    participant Invariant as Invariant Validator

    Test->>Factory: Request Isolated Customer Context
    Factory->>App: Register Unique Customer (UUID / Timestamp)
    App-->>Factory: Customer Created (e.g., ID: 13766, Account: 16785)
    Factory->>App: Deposit Known Baseline Balance ($500.00)
    Factory-->>Test: Return TestCustomerContext (Username, Accounts, Balances)
    Test->>App: Execute Financial Workflow (e.g., Transfer $50.00)
    App-->>Test: Mutation Response
    Test->>Invariant: Verify Post-Mutation State via Independent API Read
    Invariant->>App: GET /accounts/{id} & /transactions
    Invariant-->>Test: Assert Invariants Hold
```

### 2.1 Factory Data Generation Standards
- **Customer Username**: `auto_user_<timestamp>_<random_hex>` (e.g., `auto_user_1731581622_a3f9`).
- **Initial Funding**: Newly registered customers receive a default CHECKING account. If higher funding is required, the factory issues an initial `POST /deposit` to set the exact starting balance deterministically.
- **Account Pairs**: For transfer tests, the factory opens a second `SAVINGS` account via `POST /createAccount`, providing two guaranteed clean accounts owned by the same isolated customer.

---

## 3. Data Cleanup & Retention Policy

1. **Public Demo Environment**:
   - Because ParaBank lacks an account deletion endpoint (`DELETE /customers/{id}`), test accounts remain in the database until Parasoft's scheduled maintenance resets.
   - The naming prefix `auto_user_` ensures that test accounts can be identified and filtered during ad-hoc queries.
2. **Controlled Local Simulator**:
   - Each test run operates in a fresh in-memory database instance, guaranteeing zero test data leakage between test runs.
