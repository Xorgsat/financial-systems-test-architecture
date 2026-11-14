# Business Workflows Specification: Banking Domain

## 1. Overview

This document maps out the core retail banking workflows implemented within ParaBank. For each workflow, we define:
- **Business Actors & Objectives**
- **Preconditions and Trigger Conditions**
- **Detailed Step-by-Step Flow**
- **Financial State Transitions & Invariants**
- **Failure Modes & Exception Paths**
- **UI and API Touchpoints**

```mermaid
flowchart TD
    REG[1. Customer Registration] --> LOGIN[2. Customer Authentication]
    LOGIN --> OVERVIEW[3. Accounts Overview]
    OVERVIEW --> OPEN[4. Open New Account]
    OVERVIEW --> TRANSFER[5. Inter-Account Transfer]
    OVERVIEW --> BILLPAY[6. Bill Payment]
    OVERVIEW --> AUDIT[7. Transaction History & Search]
    OVERVIEW --> LOAN[8. Loan Application]
    OVERVIEW --> PROFILE[9. Update Customer Profile]
    LOGIN --> LOGOUT[10. Session Termination / Logout]
```

---

## 2. Detailed Workflow Catalog

### Workflow 1: Customer Registration & Initial Account Provisioning

- **Business Objective**: Onboard a new retail banking customer and issue an initial checking account.
- **Actor**: Prospective Customer / Guest User.
- **Preconditions**:
  - Unique username not already registered in the system.
  - Complete personal information (First Name, Last Name, Street, City, State, Zip, Phone, SSN).
- **Trigger**: Submission of registration form at `register.htm` or automated factory payload.
- **Workflow Sequence**:
  1. User navigates to `register.htm`.
  2. User inputs personal profile data and creates credentials.
  3. System validates presence of mandatory fields (client-side and server-side).
  4. System inserts Customer record into database.
  5. System triggers automatic provisioning of initial `CHECKING` account with opening balance (default: \$515.50).
  6. User session is initialized and redirected to welcome screen (`/register.htm`).
- **Postconditions**:
  - Customer record exists and is retrievable via `GET /services/bank/customers/{customerId}`.
  - Exactly one `CHECKING` account exists with non-zero opening balance.
  - Customer can immediately authenticate with submitted credentials.
- **Failure Paths**:
  - Existing username submission: System displays `"This username already exists."`
  - Missing mandatory fields: System displays inline error messages (e.g., `"First name is required."`).

---

### Workflow 2: Authentication & Session Lifecycle

- **Business Objective**: Verify customer credentials and issue secure session credentials for UI interaction.
- **Actors**: Registered Customer, Web Browser.
- **Preconditions**: Customer account is active.
- **Workflow Sequence**:
  1. User enters username and password in `#loginPanel` form.
  2. POST request submitted to `login.htm`.
  3. Server validates credentials against customer table.
  4. Upon success, HTTP session attribute `user` is set, returning `JSESSIONID`.
  5. User is redirected to `overview.htm`.
- **Session Termination**:
  - User clicks `"Log Out"` link (`logout.htm`).
  - Server invalidates HTTP session. Subsequent access to `overview.htm` redirects to `login.htm`.
- **API Discrepancy**:
  - REST API endpoint `GET /services/bank/login/{username}/{password}` is stateless; returns Customer entity JSON directly with no session token or cookie requirement.

---

### Workflow 3: New Account Opening & Initial Funding

- **Business Objective**: Open an additional banking product (Savings or Checking) funded from an existing liquid account.
- **Actor**: Authenticated Customer.
- **Preconditions**:
  - Customer possesses at least one funded account with available balance \ge \$100.00.
- **Workflow Sequence**:
  1. Customer navigates to `openaccount.htm`.
  2. UI queries `/services_proxy/bank/customers/{customerId}/accounts` to populate funding account dropdown.
  3. Customer selects product type (`0` = CHECKING, `1` = SAVINGS) and source account.
  4. Customer clicks `"Open New Account"`.
  5. System triggers `POST /services/bank/createAccount?customerId=X&newAccountType=Y&fromAccountId=Z`.
  6. System creates new Account record.
  7. System debits \$100.00 from source account and credits \$100.00 to new account.
  8. System records `"Debit"` transaction on source and `"Credit"` transaction on destination.
- **Financial Invariants**:
  $$\text{Balance}_{\text{source, after}} = \text{Balance}_{\text{source, before}} - 100.00$$
  $$\text{Balance}_{\text{new, after}} = 100.00$$
  $$\sum \text{Balances}_{\text{customer, after}} = \sum \text{Balances}_{\text{customer, before}}$$

---

### Workflow 4: Inter-Account Fund Transfer

- **Business Objective**: Move liquid funds between two customer accounts or to a third-party account within the institution.
- **Actor**: Authenticated Customer.
- **Preconditions**:
  - Source account ID is valid.
  - Destination account ID is valid.
  - Transfer amount $A > 0.00$.
- **Workflow Sequence**:
  1. Customer navigates to `transfer.htm`.
  2. Form loads source and destination account selectors.
  3. Customer enters transfer amount $A$ and submits transfer form.
  4. System executes `POST /services/bank/transfer?fromAccountId=S&toAccountId=D&amount=A`.
  5. Source account balance is reduced by $A$.
  6. Destination account balance is increased by $A$.
  7. System registers two independent transaction audit records:
     - Account $S$: Type `Debit`, Amount $A$, Description `"Funds Transfer Sent"`.
     - Account $D$: Type `Credit`, Amount $A$, Description `"Funds Transfer Received"`.
  8. UI displays confirmation banner `#showResult` with formatted amount.
- **Conservation of Value Invariant**:
  $$\text{Balance}_S' + \text{Balance}_D' = \text{Balance}_S + \text{Balance}_D$$
- **Observed Defect / Risk**: ParaBank permits overdrafts to negative balances and does not reject identical source and destination accounts.

---

### Workflow 5: Bill Payment Execution

- **Business Objective**: Disburse funds to an external commercial payee from a specified customer account.
- **Actor**: Authenticated Customer.
- **Preconditions**:
  - Valid payee contact and account details provided.
  - Source account selected.
  - Payment amount $P > 0.00$.
- **Workflow Sequence**:
  1. Customer accesses `billpay.htm`.
  2. Customer inputs Payee Name, Street Address, City, State, Zip, Phone, Payee Account Number, and Confirmation Account Number.
  3. Customer enters Payment Amount and selects Source Account.
  4. System verifies account number match and field completeness.
  5. System executes `POST /services/bank/billpay?accountId=S&amount=P` with Payee JSON payload.
  6. System debits amount $P$ from Account $S$.
  7. System records single transaction: Type `Debit`, Amount $P$, Description `"Bill Payment to <PayeeName>"`.
  8. System returns `BillPayResult` confirming `payeeName`, `amount`, and `accountId`.
- **Financial Invariant**:
  $$\text{Balance}_S' = \text{Balance}_S - P$$

---

### Workflow 6: Transaction Search & Audit Trail Inspection

- **Business Objective**: Inspect historical ledger activity, verify posted transactions, and filter by criteria.
- **Actor**: Customer / Auditor.
- **Preconditions**: Target account exists and has recorded activity.
- **Workflow Sequence**:
  1. User accesses Account Activity (`activity.htm?id=X`) or Find Transactions (`findtrans.htm`).
  2. User specifies filter parameters:
     - By Transaction ID (`GET /services/bank/transactions/{id}`)
     - By Date (`GET /services/bank/accounts/{id}/transactions/onDate/{date}`)
     - By Date Range (`GET /services/bank/accounts/{id}/transactions/fromDate/{from}/toDate/{to}`)
     - By Amount (`GET /services/bank/accounts/{id}/transactions/amount/{amount}`)
  3. System returns matching transaction array.
  4. For each transaction, UI renders Date, Description, Debit (-), or Credit (+).
- **Audit Invariant**:
  Every debit/credit operation must persist an immutable transaction record identifiable by unique integer ID and linked to the corresponding account.
