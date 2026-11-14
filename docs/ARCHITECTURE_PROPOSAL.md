# Architecture Proposal: Hybrid Banking Quality Engineering Framework

## 1. Architectural Mission & Principles

The primary objective of this architecture is to provide an enterprise-grade, portfolio-quality Quality Engineering Framework that treats banking software with the rigorous discipline required for financial systems.

### Core Architectural Principles
1. **Financial State Over UI Appearance**: Never trust a UI success toast or confirmation banner alone. Every state-altering financial workflow must be independently verified via backchannel REST state inspections.
2. **Strict Separation of Concerns**:
   - **TypeScript + Playwright**: Dedicated to end-to-end browser workflows, customer journey simulation, DOM state transitions, client-side validation, and session handling.
   - **Python + pytest**: Dedicated to independent API contract validation, high-precision financial invariant verification, negative/boundary fuzzing, duplicate submission analysis, and controlled simulation.
3. **Deterministic Decoupling**: Tests must never rely on fixed shared user accounts (`john`). Every test suite or test scenario provisions isolated, ephemeral test customers and accounts.
4. **Controlled Simulator Boundary**: Public demo automation is cleanly separated from the **Controlled Transaction Simulator**, an embedded Python engine designed to test ACID guarantees, strict overdraft rejections, and true idempotency without relying on or abusing the public demo server.

---

## 2. System Architecture Diagram

```mermaid
flowchart TD
    subgraph Execution & CI Tier [GitHub Actions / Local CLI]
        GA_PW["Playwright CI Job (Node.js 20+)"]
        GA_PY["pytest CI Job (Python 3.12+)"]
        GA_QG["Quality Gates & Reconciliation"]
    end

    subgraph TypeScript Automation Engine [typescript/]
        CONFIG_TS["Configuration & Env Loader"]
        POM["Page Object Models (Login, Register, Transfer, BillPay, etc.)"]
        WORKFLOWS["Business Workflows (CustomerJourney, TransferWorkflow)"]
        FIXTURES_TS["Playwright Custom Fixtures (Authenticated User, Isolated Customer)"]
        RUNNER_TS["Playwright Test Runner"]
    end

    subgraph Python Automation Engine [python/]
        CONFIG_PY["Settings & Config Loader (Pydantic / Decouple)"]
        CLIENTS["Banking REST Clients (AuthClient, AccountClient, TransferClient, BillPayClient)"]
        SCHEMAS["OpenAPI / Pydantic Contract Models"]
        INVARIANTS["Financial Invariant Validators (Decimal Math)"]
        DATA_FACTORY["Test Data Factory (Faker + Dynamic REST Provisioning)"]
        RUNNER_PY["pytest Test Runner (Custom Markers, Fixtures)"]
    end

    subgraph Controlled Extension [python/src/banking_quality/simulator/]
        SIM_CORE["In-Memory ACID Transaction Engine"]
        SIM_IDEMP["Idempotency Key Store & Lock Manager"]
        SIM_LEDGER["Double-Entry Transaction Ledger"]
    end

    subgraph Shared Integration Artifacts [test-data/]
        ARTIFACTS["JSON Run Context & Reconciliation Exchange Artifacts"]
    end

    subgraph Target Application Under Test
        PARABANK_UI["ParaBank Web Application (*.htm)"]
        PARABANK_API["ParaBank REST Services (/services/bank/*)"]
    end

    GA_PW --> RUNNER_TS
    GA_PY --> RUNNER_PY
    GA_QG --> ARTIFACTS

    RUNNER_TS --> POM
    POM --> PARABANK_UI
    FIXTURES_TS --> WORKFLOWS
    WORKFLOWS --> POM

    RUNNER_PY --> CLIENTS
    CLIENTS --> PARABANK_API
    CLIENTS --> SCHEMAS
    RUNNER_PY --> INVARIANTS
    RUNNER_PY --> DATA_FACTORY

    RUNNER_TS -.->|Exports Execution State| ARTIFACTS
    RUNNER_PY -.->|Reconciles UI Artifacts| ARTIFACTS

    RUNNER_PY --> SIM_CORE
    SIM_CORE --> SIM_LEDGER
    SIM_CORE --> SIM_IDEMP
```

---

## 3. Layer Specifications

### 3.1 Playwright TypeScript Framework (`typescript/`)
- **Locators**: Accessible roles (`getByRole`), labels (`getByLabel`), and stable IDs (`#transferForm`, `#accountTable`). No fragile brittle XPath or index-based CSS.
- **Page Objects**:
  - `LoginPage`: Authentication form, error handling, session setup.
  - `RegistrationPage`: Customer onboarding, form validation errors.
  - `AccountsOverviewPage`: Account table reading, row extraction, balance formatting.
  - `OpenAccountPage`: Account type selection, initial deposit funding.
  - `TransferPage`: Inter-account transfer, client-side validation checks.
  - `BillPayPage`: Payee form input, verify account mismatch checks.
  - `AccountActivityPage`: Transaction table inspection, period/type filtering.
- **Workflows**: High-level abstractions that compose multiple page actions into verifiable business journeys (e.g. `registerAndFundAccount`).
- **Precision Monetary Representation**: Amount values handled using integer cents or explicit string parsing to avoid floating-point errors.

### 3.2 Python pytest API Framework (`python/`)
- **HTTP Client**: Reusable HTTP abstraction (`BaseApiClient`) with explicit timeouts, request/response logging, header management, and sensitive credential masking.
- **Modular Sub-Clients**:
  - `AuthApiClient`: Login, customer profile queries.
  - `AccountApiClient`: Account creation, balance retrieval, account listings.
  - `TransferApiClient`: Single and multi-account transfers, boundary testing.
  - `BillPayApiClient`: Payee disbursement, response parsing.
  - `TransactionApiClient`: Ledger search, ID lookup, date/amount filters.
- **Financial Invariant Validators**: Encapsulated validators that enforce:
  $$S_{\text{after}} = S_{\text{before}} - A$$
  $$D_{\text{after}} = D_{\text{before}} + A$$
  $$S_{\text{after}} + D_{\text{after}} = S_{\text{before}} + D_{\text{before}}$$
  using Python's `decimal.Decimal` module with strict quantization.
- **Contract Validation**: Validates response JSON schemas against OpenAPI 3.0 specifications.

### 3.3 UI/API Cross-Language Consistency Protocol
To prevent fragile runtime coupling while enabling end-to-end consistency validation, the framework uses an **Artifact Exchange Mechanism**:
1. Playwright executes a browser-driven transfer or bill payment.
2. Upon completion, Playwright serializes a typed JSON artifact to `test-data/exchange/ui_transfer_<run_id>.json`:
   ```json
   {
     "executionId": "run-20261114-01",
     "sourceAccountId": 16785,
     "destinationAccountId": 16896,
     "transferredAmount": "25.50",
     "timestamp": "2026-11-14T10:54:22Z"
   }
   ```
3. A dedicated Python consistency test (`test_ui_api_consistency.py`) ingests this artifact, directly queries `/accounts/{id}` and `/transactions`, and asserts that the backchannel database state perfectly reflects the UI workflow.

### 3.4 Controlled Transaction Simulator Extension (`python/src/banking_quality/simulator/`)
Because ParaBank lacks ACID rollback, true concurrency control, overdraft rejection, and idempotency, we build an isolated in-memory Python simulator providing:
- Double-entry ledger architecture.
- Strict optimistic/pessimistic concurrency locking.
- Thread-safe balance mutations.
- Idempotency key tracking with cached responses.
- Immediate rollback upon insufficient funds.
This gives the project full test coverage for enterprise banking guarantees that cannot be tested on the public demo.
