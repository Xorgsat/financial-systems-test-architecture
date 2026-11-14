# Test Execution Guide: Hybrid Quality Engineering Framework

## 1. Prerequisites & Environment Setup

### System Requirements:
- **Node.js**: v18.0.0 or higher
- **Python**: v3.10 or higher (Python 3.12 recommended; `uv` supported)
- **Git**
- **Operating System**: macOS, Linux, or Windows (WSL2 recommended)

### Clone & Configure Environment
```bash
# Clone the repository
git clone https://github.com/your-org/banking-quality-engineering.git
cd banking-quality-engineering

# Copy environment configuration template
cp .env.example .env
```

---

## 2. TypeScript / Playwright Automation Setup

### Installation
```bash
cd typescript

# Install npm dependencies
npm install

# Install Playwright browser binaries (Chromium only for fast execution)
npx playwright install --with-deps chromium
```

### Execution Commands
```bash
# Run Playwright Smoke Suite
npm run test:smoke

# Run All Playwright Regression Tests
npm test

# Run with Playwright UI Test Runner (Interactive Mode)
npm run test:ui

# Run with Headed Browser (visible browser window)
npm run test:headed

# View Last Playwright HTML Test Report
npm run report
```

---

## 3. Python / pytest Automation Setup

### Virtual Environment Setup
```bash
cd python

# Option A: Using uv (Fastest)
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# Option B: Standard Python venv
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

### Execution Commands
```bash
# Run Python Smoke Suite
pytest -m smoke -v

# Run API Contract Tests
pytest -m contract -v

# Run Financial Transaction & Invariant Tests
pytest -m transaction -v

# Run Negative & Boundary Scenarios
pytest -m "negative or boundary" -v

# Run Controlled Simulator Tests (ACID, Concurrency, Idempotency)
pytest -m controlled -v

# Run Complete Python Test Suite with HTML and JUnit Reports
pytest --html=../reports/pytest-report.html --junitxml=../reports/pytest-results.xml -v
```

---

## 4. UI/API Consistency Reconciler Execution

To execute the cross-tier consistency check:
```bash
# 1. Run Playwright Transfer Journey (generates run exchange artifact in test-data/exchange/)
cd typescript
npm run test:consistency

# 2. Run Python Reconciler (verifies REST balance matches Playwright UI artifact)
cd ../python
source .venv/bin/activate
pytest tests/consistency/test_ui_api_consistency.py -v
```

---

## 5. Continuous Integration (CI/CD)

The framework includes GitHub Actions workflows located in `.github/workflows/`:
1. `playwright.yml`: Executes TypeScript linting, type checks, and Playwright UI tests.
2. `pytest.yml`: Executes Python static analysis, contract tests, and invariant validation.
3. `quality-gates.yml`: Executes full end-to-end regression across both suites and publishes consolidated reports.
