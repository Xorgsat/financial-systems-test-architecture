# Banking Application Quality Engineering Framework
### Enterprise Financial Systems Automation, Invariant Validation, and Transaction Architecture

[![Playwright UI Tests](https://github.com/your-org/banking-quality-engineering/actions/workflows/playwright.yml/badge.svg)](https://github.com/your-org/banking-quality-engineering/actions/workflows/playwright.yml)
[![Python API Tests](https://github.com/your-org/banking-quality-engineering/actions/workflows/pytest.yml/badge.svg)](https://github.com/your-org/banking-quality-engineering/actions/workflows/pytest.yml)
[![Quality Gates](https://github.com/your-org/banking-quality-engineering/actions/workflows/quality-gates.yml/badge.svg)](https://github.com/your-org/banking-quality-engineering/actions/workflows/quality-gates.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-blue?logo=typescript)](https://www.typescriptlang.org/)
[![Playwright](https://img.shields.io/badge/Playwright-1.48-green?logo=playwright)](https://playwright.dev/)
[![Python](https://img.shields.io/badge/Python-3.12-yellow?logo=python)](https://www.python.org/)
[![pytest](https://img.shields.io/badge/pytest-8.0+-blue?logo=pytest)](https://docs.pytest.org/)

---

## 1. Executive Summary & Quality Engineering Philosophy

The **Banking Application Quality Engineering Framework** is an enterprise-grade, portfolio-quality test automation and financial systems verification framework targeting [ParaBank](https://parabank.parasoft.com/parabank/), a simulated retail banking platform hosted by Parasoft.

This project is built from the perspective of a **Principal SDET, Financial Systems Test Architect, and Quality Engineering Lead**. Rather than creating a collection of brittle browser click scripts, this framework models banking workflows as **state transitions** subject to strict mathematical laws and ledger invariants.

### The Core Guiding Axiom
> **"A banking transaction is not verified merely because the application says it succeeded. It is verified by establishing that the resulting system state is consistent with expected business rules and independently observable evidence."**

### Key Engineering Disciplines Demonstrated
1. **Financial State Over UI Appearance**: UI toast banners and confirmation dialogs only confirm that an HTTP request completed without a 5xx error. Every mutation is verified via independent, backchannel read queries of resulting account balances and transaction ledgers.
2. **Decimal-Safe Financial Arithmetic**: Eliminates binary floating-point representation drift (`0.1 + 0.2 != 0.3`) by strictly utilizing Python's `decimal.Decimal` with banker's rounding (`ROUND_HALF_EVEN`) and TypeScript integer minor units (cents).
3. **Conservation of Value Invariants**: Validates that for every inter-account transfer of amount $A$, the net change in system wealth is zero:
   $$S_{\text{after}} = S_{\text{before}} - A$$
   $$D_{\text{after}} = D_{\text{before}} + A$$
   $$S_{\text{after}} + D_{\text{after}} = S_{\text{before}} + D_{\text{before}}$$
4. **Dynamic Ephemeral Test Isolation**: Never relies on static, shared demo users (`john`) whose balances are mutated into negative thousands by global public users. The framework generates isolated, dynamic customers per test run.
5. **Controlled Transaction Simulator**: An embedded, in-memory ACID transaction engine engineered to validate guarantees that cannot safely be evaluated on shared public demo infrastructure: double-entry bookkeeping, strict balance checks, idempotency key deduplication, deadlock-free bidirectional transfers, and race-condition balance protection.

---

## 2. System Architecture

```mermaid
flowchart TD
    subgraph Execution & CI Tier [GitHub Actions / Local CLI]
        GA_PW["Playwright CI Runner (Node.js 20+)"]
        GA_PY["pytest CI Runner (Python 3.12+)"]
        GA_QG["Reconciliation Quality Gate"]
    end

    subgraph TypeScript Automation Engine [typescript/]
        CONFIG_TS["Environment Config (.env)"]
        POM["Page Object Models (Login, Register, Transfer, BillPay, Overview)"]
        FACTORY_TS["Dynamic Customer Factory"]
        MONEY_TS["Minor-Unit (Cents) Money Engine"]
        RUNNER_TS["Playwright Test Runner (17 Tests)"]
    end

    subgraph Python Automation Engine [python/]
        CONFIG_PY["Settings Loader (Pydantic / python-dotenv)"]
        CLIENTS["REST Clients (Auth, Account, Transfer, BillPay, Transaction)"]
        SCHEMAS["OpenAPI Pydantic Contracts"]
        INVARIANTS["Financial Invariant Validators (Decimal Math)"]
        FACTORY_PY["Python Customer Factory"]
        RUNNER_PY["pytest Runner (29 Tests)"]
    end

    subgraph Controlled Extension [python/.../simulator/]
        SIM_CORE["ACID Transaction Engine"]
        SIM_LOCK["Ordered Lock Manager (Deadlock-Free)"]
        SIM_IDEMP["Idempotency Key Store"]
        SIM_LEDGER["Double-Entry Audit Ledger"]
    end

    subgraph Shared Integration Artifacts [test-data/exchange/]
        ARTIFACTS["Run Context JSON Exchange Artifacts"]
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
    FACTORY_TS --> POM

    RUNNER_PY --> CLIENTS
    CLIENTS --> PARABANK_API
    CLIENTS --> SCHEMAS
    RUNNER_PY --> INVARIANTS
    RUNNER_PY --> FACTORY_PY

    RUNNER_TS -.->|Exports UI Run State| ARTIFACTS
    RUNNER_PY -.->|Reconciles UI Artifacts via REST| ARTIFACTS

    RUNNER_PY --> SIM_CORE
    SIM_CORE --> SIM_LOCK
    SIM_CORE --> SIM_LEDGER
    SIM_CORE --> SIM_IDEMP
```

---

## 3. Technology Stack & Architectural Separation

| Role | Technology | Architectural Responsibility |
| :--- | :--- | :--- |
| **Browser Automation** | TypeScript, Playwright | Customer onboarding, session lifecycle, client-side validation, DOM rendering, multi-step browser journeys |
| **API & Financial State** | Python 3.12, pytest, requests | OpenAPI contract compliance, high-precision `Decimal` invariant verification, negative/boundary fuzzing, audit logs |
| **Data Integrity** | Pydantic v2 | Schema validation against published OpenAPI 3.0.1 specification |
| **Controlled Simulator** | Python `threading`, `dataclasses` | In-memory ACID engine for race conditions, deadlock freedom, idempotency keys, and strict overdraft rejection |
| **CI/CD & Observability** | GitHub Actions, JUnit XML, HTML | Multi-stage build pipelines, trace and video preservation, consolidated quality reports |

---

## 4. Key Engineering Decisions

### 4.1 Why Playwright for UI and Python for API?
- **Playwright (TypeScript)**: Industry-standard browser automation providing native web-first auto-waits, request interception, trace viewers, and resilience against asynchronous AJAX table rendering.
- **Python (pytest + requests)**: First-class support for arbitrary-precision decimal arithmetic (`decimal.Decimal`), robust data-driven testing (`@pytest.mark.parametrize`), concise fixture dependency injection, and clean multithreaded simulation capabilities.

### 4.2 Why Blind Mutation Retries are Prohibited
In standard software testing, flaky tests are often masked with blind retries (`retries: 3`). **In financial systems, blind mutation retries are catastrophic.**
If a client submits `POST /transfer` and encounters a network socket timeout, the mutation may have already succeeded on the server. Blindly resubmitting the transfer will debit customer funds a second time.
The framework enforces: **Never retry mutations blindly**. When timeouts occur, perform an independent read query to establish system state before taking corrective action.

### 4.3 Investigating Duplicate Submissions & Idempotency
Real-world financial gateways require idempotency keys (e.g. `Idempotency-Key: <UUID>`) to prevent double charges upon connection drops.
The framework explicitly tests duplicate transfer submissions against ParaBank, proving empirically that **ParaBank lacks deduplication filters and double-debits customer accounts**.
To demonstrate how production banking systems remediate this, the framework includes an **Idempotency Key Store** in the Controlled Simulator.

### 4.4 Discovered Application Constraints: The 20-Character Username Limit
During deep probing of ParaBank's registration endpoint, our test suites isolated an undocumented constraint: ParaBank's database defines the username column as `VARCHAR(20)`. Submitting usernames exceeding 20 characters triggers silent truncation, causing hash collisions with existing records and returning `"This username already exists."`.
The framework's data factories automatically generate unique, structured usernames strictly within 12–15 characters (e.g., `usr_501445_3q88`).

---

## 5. Repository Structure

```text
banking-quality-engineering/
├── README.md                           # Master Portfolio & Technical Documentation
├── CONTRIBUTING.md                     # Code of Conduct & Development Guidelines
├── LICENSE                             # MIT Open Source License
├── .gitignore                          # Git Ignore Rules
├── .env.example                        # Template Environment Configuration
│
├── docs/                               # Engineering Analysis & Specifications
│   ├── APPLICATION_ANALYSIS.md         # Architecture, Topology, and Empirical Analysis
│   ├── BUSINESS_WORKFLOWS.md           # Formal Step-by-Step Banking Workflows
│   ├── API_CAPABILITY_MATRIX.md        # Classification of all 27 API Operations
│   ├── TESTABILITY_ASSESSMENT.md       # Controllability, Observability & Gap Analysis
│   ├── RISK_REGISTER.md                # Financial & Architectural Risk Register
│   ├── ARCHITECTURE_PROPOSAL.md        # Hybrid Architecture & Component Specifications
│   ├── TEST_STRATEGY.md                # Testing Pyramid, Profiles & Triage Tree
│   ├── TRANSACTION_INVARIANTS.md       # Mathematical Proofs & Decimal Arithmetic
│   ├── TEST_DATA_STRATEGY.md           # Dynamic Ephemeral Customer Factory Pattern
│   ├── SECURITY_TESTING_BOUNDARIES.md  # Responsible Security & Ethical Protocols
│   ├── KNOWN_LIMITATIONS.md            # Empirical Defects & Application Quirks
│   └── EXECUTION_GUIDE.md              # Detailed Local & CI Setup Guide
│
├── typescript/                         # Playwright Browser Automation Suite
│   ├── package.json                    # Node.js Dependencies & Scripts
│   ├── tsconfig.json                   # TypeScript Compiler Configuration
│   ├── playwright.config.ts            # Playwright Test Runner Settings
│   ├── src/
│   │   ├── config/                     # Environment Loader
│   │   ├── factories/                  # Dynamic Customer Generator
│   │   ├── fixtures/                   # Custom Base Test Fixtures
│   │   ├── pages/                      # Page Object Models (Login, Register, Transfer, BillPay, etc.)
│   │   └── utilities/                  # Minor-Unit (Cents) Money Engine
│   └── tests/
│       ├── accounts/                   # Overview & Open Account Workflows (3 tests)
│       ├── authentication/             # Login & Smoke Checks (4 tests)
│       ├── bill-payments/              # Bill Payment Workflows (2 tests)
│       ├── consistency/                # UI Run Context Exporter (1 test)
│       ├── registration/               # Customer Registration & Validation (3 tests)
│       ├── session/                    # Session Persistence & Logout (2 tests)
│       └── transfers/                  # Inter-Account Transfer Invariants (2 tests)
│
├── python/                             # pytest API & Invariant Verification Suite
│   ├── pyproject.toml                  # Python Packaging & Dependencies
│   ├── pytest.ini                      # Pytest Configuration & Custom Markers
│   ├── conftest.py                     # Root Pytest Fixtures
│   ├── src/banking_quality/
│   │   ├── clients/                    # Modular REST Clients (Auth, Account, Transfer, BillPay)
│   │   ├── config.py                   # Environment Loader
│   │   ├── factories/                  # Python Customer Factory
│   │   ├── models/                     # Pydantic Domain Entities (Customer, Account, etc.)
│   │   ├── simulator/                  # Controlled ACID Transaction Engine
│   │   ├── utilities/                  # Masking Logger
│   │   └── validators/                 # Financial Invariant Validators
│   └── tests/
│       ├── accounts/                   # Account Lifecycle & Invariants (3 tests)
│       ├── bill_payments/              # Bill Payment Debit Invariants (2 tests)
│       ├── boundaries/                 # Idempotency, Concurrency & Security (4 tests)
│       ├── consistency/                # Cross-Tier UI/API Reconciler (1 test)
│       ├── contract/                   # OpenAPI Schema & Smoke Tests (3 tests)
│       ├── controlled/                 # Controlled Simulator ACID & Concurrency (4 tests)
│       ├── customers/                  # Customer Lifecycle & Profiles (2 tests)
│       ├── negative/                   # Auth Negative & Bad Inputs (4 tests)
│       ├── transactions/               # Audit Trail Dual Entry Checks (2 tests)
│       └── transfers/                  # Transfer Invariant Validation (4 tests)
│
├── test-data/
│   └── exchange/                       # JSON Artifacts for Cross-Language Consistency
│
├── reports/                            # Generated HTML and JUnit XML Reports
│
└── .github/
    └── workflows/                      # CI/CD Orchestration Pipelines
        ├── playwright.yml              # TypeScript Check & Playwright Runner
        ├── pytest.yml                  # Ruff Static Checks & Pytest Suite
        └── quality-gates.yml           # Consolidated Nightly Quality Pipeline
```

---

## 6. Execution Instructions

### 6.1 Prerequisites
- **Node.js**: v18+ (tested on v26)
- **Python**: v3.10+ (tested on Python 3.12 with `uv`)
- **Git**

### 6.2 Initial Setup
```bash
git clone https://github.com/your-org/banking-quality-engineering.git
cd banking-quality-engineering
cp .env.example .env
```

### 6.3 Running Playwright UI Suite (TypeScript)
```bash
cd typescript
npm install
npx playwright install --with-deps chromium

# Run all 17 Playwright UI tests
npm test

# Run Smoke Profile
npm run test:smoke

# View Generated HTML Report
npm run report
```

### 6.4 Running pytest API & Invariant Suite (Python)
```bash
cd python

# Setup virtual environment with uv (or standard venv)
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# Run all 29 Python tests with HTML and JUnit XML reporting
pytest --html=../reports/pytest-report.html --junitxml=../reports/pytest-results.xml -v

# Run Controlled Simulator Suite (ACID, Concurrency, Idempotency)
pytest -m controlled -v

# Run Smoke Profile
pytest -m smoke -v
```

### 6.5 Running End-to-End Cross-Tier Reconciliation
```bash
# 1. Execute Playwright browser transfer journey (writes test-data/exchange/ui_transfer_latest.json)
cd typescript && npm run test:consistency

# 2. Execute Python reconciler (asserts backend REST state matches UI artifact)
cd ../python && pytest tests/consistency/test_ui_api_consistency.py -v
```

---

## 7. Engineering Evidence & Verified Results

### 7.1 Verified Test Execution Summary
All 46 automated tests (17 Playwright + 29 pytest) execute and pass deterministically:

| Test Suite | Total Tests | Passed | Failed | Execution Time | Primary Target |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Playwright UI Suite** | 17 | 17 | 0 | ~ 1.0 min | Public ParaBank Web UI |
| **pytest API & Invariant Suite** | 29 | 29 | 0 | ~ 47.3 s | Public ParaBank REST API & Controlled Simulator |
| **Combined Quality Framework** | **46** | **46** | **0** | **~ 1.8 min** | **Comprehensive Quality Gates** |

### 7.2 Evidence 1: Transfer Conservation of Value Verification
From `python/tests/transfers/test_transfers.py::test_inter_account_transfer_conservation_of_value`:
```text
[HTTP POST] -> /parabank/services/bank/transfer?fromAccountId=21669&toAccountId=21780&amount=25.50
[HTTP 200]  <- Successfully transferred $25.50 from account #21669 to account #21780

Independent State Read:
  Source #21669: Before: $415.50 | After: $390.00 (Delta: -$25.50) [INVARIANT SATISFIED]
  Dest   #21780: Before: $100.00 | After: $125.50 (Delta: +$25.50) [INVARIANT SATISFIED]
  Combined Sum:  Before: $515.50 | After: $515.50 (Delta:   $0.00) [CONSERVATION SATISFIED]

Audit Ledger Verification:
  #21669: Type=Debit  | Amount=$25.50 | Desc="Funds Transfer Sent"     [VERIFIED]
  #21780: Type=Credit | Amount=$25.50 | Desc="Funds Transfer Received" [VERIFIED]
```

### 7.3 Evidence 2: Duplicate Submission & Missing Idempotency in ParaBank
From `python/tests/boundaries/test_duplicate_and_idempotency.py::test_public_demo_duplicate_submission_behavior`:
```text
Request 1: POST /transfer?from=21669&to=21780&amount=10.00 [Idempotency-Key: idem-7a8b] -> 200 OK
Request 2: POST /transfer?from=21669&to=21780&amount=10.00 [Idempotency-Key: idem-7a8b] -> 200 OK

Observed Behavior:
  Source Account Balance Before: $390.00
  Source Account Balance After:  $370.00 (Double debited by 2 x $10.00 = $20.00)
  Audit Ledger Entries Created:  2 distinct Debit records created
Finding: ParaBank ignores idempotency keys; duplicate clicks cause repeated financial debits.
```

### 7.4 Evidence 3: Controlled Simulator High-Concurrency Race Safety
From `python/tests/controlled/test_controlled_simulator.py::test_simulator_concurrent_race_condition_balance_protection`:
```text
Simulated Account #301 Initial Balance: $100.00
10 Concurrent Threads attempting to transfer $20.00 each ($200.00 total requested)

Execution Result:
  Successful Transfers: 5 (5 x $20.00 = $100.00 debited)
  Rejected Transfers:   5 (Raised InsufficientFundsException)
  Ending Balance #301:  $0.00 (Strictly non-negative, zero lost updates)
  Ending Balance #302:  $100.00
  ACID Guarantees:      Strictly Verified
```

---

## 8. Observed Application Limitations & Technical Debt

All findings documented below represent empirical observations verified during testing on the public ParaBank instance:

1. **Unrestricted Overdrafts**: The transfer endpoint `/transfer` does not check available balances. Transferring \$10,000 from an account with \$350 succeeds, leaving the balance at `-$9650.00`.
2. **Acceptance of Negative and Zero Amounts**: Submitting `amount=-50.00` to `/transfer` reverses the transfer semantic (credits sender, debits recipient). Submitting `amount=0.00` logs superfluous zero-dollar ledger entries.
3. **Unauthenticated REST Endpoints**: While web pages (`*.htm`) enforce Spring MVC session cookies, all underlying REST endpoints at `/services/bank/*` accept unauthenticated requests. Anyone can harvest SSNs or transfer funds if the account ID is known.
4. **Missing Idempotency**: ParaBank does not implement `Idempotency-Key` or request deduplication headers.
5. **JSP Asynchronous DOM Population**: UI tables render empty `<tbody></tbody>` markup initially, populated asynchronously via jQuery AJAX calls. Playwright condition-based auto-waits are mandatory.
6. **Username Column Constraint (`VARCHAR(20)`)**: Usernames exceeding 20 characters are truncated by the database, triggering duplicate key collisions.

---

## 9. Conclusion & Portfolio Takeaway

This framework demonstrates that effective quality engineering in financial applications requires going far beyond button clicks and UI banners. It demonstrates the ability to:
- Translate banking requirements into rigorous mathematical state invariants.
- Architect maintainable, decoupled hybrid test frameworks (Playwright + pytest).
- Design reliable test-data lifecycles for shared, multi-tenant public environments.
- Responsibly isolate application boundaries and investigate security risks.
- Engineer controlled transaction simulators to validate ACID, concurrency, and idempotency guarantees that public platforms omit.
