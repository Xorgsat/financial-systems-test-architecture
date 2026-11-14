# Application Analysis: ParaBank Financial System

## 1. Executive Summary & Purpose

This document provides a comprehensive architectural and behavioral analysis of the target application: **ParaBank** (`https://parabank.parasoft.com/parabank/`), a simulated retail banking platform developed and maintained by Parasoft.

The analysis is conducted from the perspective of a **Principal Financial Systems Test Architect & Quality Engineering Lead**. It examines the application's domain model, presentation tier, service layer, transaction processing mechanisms, session lifecycle, and underlying architectural boundaries.

> [!IMPORTANT]
> **Scope Limitation**: ParaBank is a demonstration platform intended for training and educational purposes. It does **not** represent production banking infrastructure, does not carry regulatory certification (PCI-DSS, PSD2, Basel III), and omits critical banking controls such as double-entry journal ledgers, ACID isolation across distributed services, and fraud detection. All findings documented herein represent empirical observations on the public demonstration instance.

---

## 2. System Architecture & Topology

### 2.1 Technology Stack Under Test
Through direct HTTP probing, DOM inspection, and source code reference (`https://github.com/parasoft/parabank`), the application topology was determined:

| Layer | Implementation Technology | Observable Characteristics |
| :--- | :--- | :--- |
| **Edge / Gateway** | Cloudflare Reverse Proxy | HTTP/2 termination, CF-Ray correlation headers, DDoS filtering |
| **Web Server / Servlet Container** | Apache Tomcat / Jetty | Standard Java Servlet architecture, JSESSIONID cookie handling |
| **Backend Framework** | Spring Framework (Spring MVC + Spring Remoting/WS) | Form-backing beans, Controller mappings (`*.htm`), WSDL/WADL endpoints |
| **API Architecture** | Apache CXF / JAX-RS (REST) + JAX-WS (SOAP) | OpenAPI 3.0.1 published at `/services/bank/openapi.yaml`, JSON/XML responses |
| **Persistence Layer** | Spring JDBC / Hibernate with in-memory HSQLDB / MySQL | Ephemeral/shared database subject to uncoordinated resets |
| **Frontend UI** | JSP + JSTL + jQuery 4.0.0 + Vanilla JS | Asynchronous AJAX calls via `/services_proxy/bank/*` to populate DOM tables |

```mermaid
flowchart TD
    subgraph Client Tier
        UI["Playwright Browser Client (TypeScript)"]
        API["API Test Client (Python Requests)"]
    end

    subgraph Edge & Proxy
        CF["Cloudflare Edge Proxy (HTTP/2, SSL)"]
    end

    subgraph Application Server [ParaBank Spring Container]
        MVC["Spring MVC Controllers (*.htm)"]
        JAXRS["Apache CXF JAX-RS Services (/services/bank/*)"]
        PROXY["Reverse Proxy Servlet (/services_proxy/bank/*)"]
        SESSION["HTTP Session Store (JSESSIONID)"]
    end

    subgraph Storage Tier
        DB[("Relational Database (HSQLDB / MySQL)")]
    end

    UI -->|HTTPS / UI Interactions| CF
    API -->|HTTPS / REST Calls| CF
    CF --> MVC
    CF --> JAXRS
    MVC --> PROXY
    PROXY --> JAXRS
    MVC <--> SESSION
    JAXRS --> DB
```

---

## 3. Domain Model & Entity Architecture

The banking domain revolves around four core entities defined in the OpenAPI 3.0.1 specification and database schema:

```mermaid
erDiagram
    CUSTOMER ||--o{ ACCOUNT : owns
    ACCOUNT ||--o{ TRANSACTION : records
    CUSTOMER ||--o{ POSITION : holds
    ACCOUNT ||--o{ BILL_PAYMENT : funds

    CUSTOMER {
        int id PK
        string firstName
        string lastName
        Address address
        string phoneNumber
        string ssn
    }

    ACCOUNT {
        int id PK
        int customerId FK
        string type "CHECKING | SAVINGS | LOAN"
        decimal balance "Monetary amount"
    }

    TRANSACTION {
        int id PK
        int accountId FK
        string type "Debit | Credit"
        long date "Epoch milliseconds"
        decimal amount "Transaction value"
        string description "Narrative"
    }

    POSITION {
        int positionId PK
        int customerId FK
        string name
        string symbol
        int shares
        decimal purchasePrice
    }
```

### 3.1 Account Types and Dynamics
1. **CHECKING (Type 0)**:
   - Default primary account created automatically upon customer registration.
   - Initial funding is populated (empirically observed at \$515.50 on fresh registrations).
   - Supports Debit and Credit transactions.
2. **SAVINGS (Type 1)**:
   - Secondary interest-bearing account opened via `/createAccount` or UI `openaccount.htm`.
   - Requires minimum funding of \$100.00 transferred immediately from an existing funding account.
3. **LOAN (Type 2)**:
   - Created automatically upon loan approval via `/requestLoan` or UI `requestloan.htm`.

---

## 4. Key Behavioral Observations & Anomalies (Empirically Verified)

During live exploration on 2026-11-14, the following behavioral quirks and critical architectural defects were empirically discovered:

### 4.1 Missing Server-Side Overdraft & Balance Validation
- **Observation**: A fund transfer of \$10,000.00 from an account with balance \$350.00 was executed successfully via `POST /services/bank/transfer`.
- **Resulting State**: Source account balance was debited to `-$9650.00`.
- **Impact**: The application permits arbitrary negative balances without credit-limit checks or overdraft protection policies.

### 4.2 Acceptance of Negative and Zero Transfer Amounts
- **Observation**: `POST /services/bank/transfer?amount=-50.00` returned HTTP 200: `"Successfully transferred $-50.00..."`.
- **Financial Result**: Subtracting a negative amount effectively credited the source account and debited the destination account, subverting the transfer semantic.
- **Zero Transfer**: Transferring \$0.00 is permitted and records debit/credit transaction history entries for zero dollars.

### 4.3 Same-Account Transfer Execution
- **Observation**: Transferring funds where `fromAccountId == toAccountId` is accepted with HTTP 200.
- **Financial Result**: The account is debited and credited simultaneously, creating two offsetting transaction records without net balance change.

### 4.4 Completely Unauthenticated REST API vs Session-Protected UI
- **Observation**: All endpoints under `/services/bank/*` (including customer profiles, account balances, transfers, and bill payments) require **zero authentication tokens or cookies**. Any external actor who knows an account ID can debit funds or retrieve personal SSNs.
- **UI Contrast**: The web UI under `*.htm` enforces session checks (`request.getSession().getAttribute("user")`) and redirects unauthenticated users to `login.htm`.

### 4.5 Absence of Idempotency & Deduplication
- **Observation**: Submitting identical transfer requests with identical `Idempotency-Key` headers resulted in duplicate executions, creating multiple debit/credit entries and decrementing balance multiple times.

### 4.6 Dynamic UI Rendering Mechanism
- **Observation**: JSP pages (`overview.htm`, `activity.htm`, `transfer.htm`) render empty container markup (`<tbody></tbody>`) on initial page load, followed by jQuery client-side AJAX calls to `/services_proxy/bank/*`.
- **Automation Impact**: Playwright tests must never rely on static page load completion; explicit waiting for AJAX table population or locator state is required.

---

## 5. Architectural Conclusions for Framework Design

1. **Independent Verification is Non-Negotiable**: UI success messages (e.g. `"Transfer Complete!"`) only indicate that the client AJAX call resolved without a 5xx error. Test assertions must independently query the REST API for both source and destination accounts to verify invariant compliance.
2. **Dynamic Isolated Test Data**: Because public demo accounts (e.g., `john`/`12212`) are subject to continuous mutation and negative balances by global users, every test suite run must generate dynamic, isolated customer records with freshly provisioned accounts.
3. **Controlled Simulator Necessity**: To test true banking guarantees—such as strict overdraft rejection, atomicity under race conditions, and distributed rollback—a dedicated **Controlled Transaction Simulator** must be engineered alongside public demo automation.
