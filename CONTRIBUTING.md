# Contributing to the Banking Application Quality Engineering Framework

Thank you for contributing to the Banking Application Quality Engineering Framework. This repository serves as a portfolio-quality demonstration of financial software test architecture, transaction invariant verification, and rigorous quality engineering discipline.

## Code of Conduct & Ethics

1. **Responsible Testing on Public Infrastructure**:
   - The primary target application (ParaBank) is a public demonstration application hosted by Parasoft.
   - Do NOT run aggressive load tests, denial-of-service simulations, or high-concurrency loops against the public target.
   - Do NOT call destructive database reset endpoints (`/cleanDB`, `/initializeDB`) on shared public environments.
   - Concurrency, stress, and race-condition simulations must target the local controlled transaction simulator or a private containerized deployment.

2. **Transaction Integrity Principles**:
   - Financial mutations must never be verified by UI banners alone. Always perform independent verification of resulting account balances and transaction history.
   - All balance calculations must use decimal-safe representations (`Decimal` in Python, integer minor units / precise arithmetic in TypeScript). Never rely on floating-point equality (`== 0.1 + 0.2`).
   - Mutations must never be retried blindly upon timeout or ambiguous errors. Verify state before deciding next steps.

## Development Workflow

### Prerequisites
- Node.js (v18+) & npm
- Python (v3.10+) with `uv` or `venv`
- Git

### TypeScript / Playwright Setup
```bash
cd typescript
npm install
npx playwright install --with-deps chromium
npm run test:smoke
```

### Python / pytest Setup
```bash
cd python
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"
pytest -m smoke
```

### Pull Request Guidelines
- Ensure all tests pass in both test suites.
- Verify TypeScript types: `npm run type-check`.
- Verify Python formatting and types: `ruff check` and `pytest`.
- Maintain architectural separation: UI workflows in TypeScript/Playwright, API contract & financial state validation in Python/pytest.
- Document any observed application defects or behavioral quirks in `docs/KNOWN_LIMITATIONS.md` or `docs/RISK_REGISTER.md`.
