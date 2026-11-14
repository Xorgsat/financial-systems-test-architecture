# Responsible Security Testing Boundaries & Protocol

## 1. Ethical Testing Mandate & Scope Limitation

ParaBank is hosted publicly by Parasoft as a demonstration application. All security verification performed within this framework adheres to responsible disclosure principles and non-disruptive testing guidelines.

> [!CAUTION]
> **Prohibited Actions on Public Infrastructure**:
> - **No Denial-of-Service (DoS / DDoS)**: No volumetric load attacks or thread starvation experiments.
> - **No Brute-Force / Credential Stuffing**: No automated password dictionary attacks against customer login endpoints.
> - **No Mass Fuzzing**: No random high-throughput payload bombardment that could destabilize web servers.
> - **No Destructive Database Operations**: Never trigger `/cleanDB` or `/initializeDB`.
> - **No Data Harvester Operations**: Do not crawl or extract personal data belonging to other demo users.

---

## 2. Permitted & Verified Security Boundaries

### 2.1 Unauthenticated REST Services (Critical Architecture Finding)
- **Vulnerability**: Every endpoint under `/parabank/services/bank/*` lacks authentication or authorization checks.
- **Evidence**:
  - `GET /services/bank/customers/12212` returns full customer PII (SSN, address, phone) without providing any cookie, bearer token, or API key.
  - `POST /services/bank/transfer?fromAccountId=12345&toAccountId=54321&amount=100` transfers money without customer session verification.
- **Framework Test Scope**:
  - Tests verify this lack of authorization by issuing stateless requests and documenting the observed vulnerability as an architectural risk.

### 2.2 Plaintext Credentials in URI Path
- **Vulnerability**: The REST login operation is implemented as `GET /services/bank/login/{username}/{password}`.
- **Risk**: Credentials in URL paths are recorded in plain text in browser histories, web server access logs, reverse proxy logs, and network monitoring tools.
- **Framework Test Scope**:
  - Functional tests verify response codes for valid and invalid credentials, and record the insecure design in the test risk register.

### 2.3 UI Session Invalidation
- **Scope**:
  - Verify that logging out via `logout.htm` properly clears the Spring MVC session bean.
  - Verify that subsequent navigation to protected pages (`overview.htm`) without a valid session cookie redirects to the login screen.
