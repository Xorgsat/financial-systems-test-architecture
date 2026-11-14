# Financial Transaction Invariants & Mathematical Formulations

## 1. Principles of Financial Invariants

In financial engineering and banking software, a financial mutation cannot be considered verified merely because the presentation layer displays a success notification or returns an HTTP 200 OK status code.

A transaction is verified **only when the observable post-mutation system state strictly satisfies predetermined mathematical invariants**.

### Fundamental Axiom: The Conservation of Value
In a closed inter-account transfer system without external fees:
$$\Delta S + \Delta D = 0$$
The quantity of value exiting the source account must equal the exact quantity of value entering the destination account.

---

## 2. Mathematical Formulations

### Invariant 1: Inter-Account Transfer Invariant
For a transfer of principal amount $A$ ($A > 0$) from source account $S$ to destination account $D$ ($S \neq D$):

1. **Source Account Debit**:
   $$S_{\text{after}} = S_{\text{before}} - A$$
2. **Destination Account Credit**:
   $$D_{\text{after}} = D_{\text{before}} + A$$
3. **Conservation of Combined Balance**:
   $$S_{\text{after}} + D_{\text{after}} = S_{\text{before}} + D_{\text{before}}$$
4. **Audit Trail Dual Entry**:
   $$\exists T_S \in \text{Transactions}(S) \text{ such that } T_S.\text{type} = \text{Debit} \land T_S.\text{amount} = A$$
   $$\exists T_D \in \text{Transactions}(D) \text{ such that } T_D.\text{type} = \text{Credit} \land T_D.\text{amount} = A$$

---

### Invariant 2: New Account Provisioning Invariant
When opening a new account $N$ funded with opening deposit $F$ from existing account $S$:

1. **Funding Account Debit**:
   $$S_{\text{after}} = S_{\text{before}} - F$$
2. **New Account Initial Balance**:
   $$N_{\text{after}} = F$$
3. **Aggregate Customer Wealth Conservation**:
   $$\sum_{k \in \text{Accounts}_{\text{customer}}} \text{Balance}_{k, \text{after}} = \sum_{k \in \text{Accounts}_{\text{customer}}} \text{Balance}_{k, \text{before}}$$
4. **Audit Posting**:
   A Debit transaction of amount $F$ is posted to $S$; a Credit transaction of amount $F$ is posted to $N$.

---

### Invariant 3: Bill Payment Invariant
For a bill payment of amount $P$ ($P > 0$) to external payee from payer account $S$:

1. **Payer Account Debit**:
   $$S_{\text{after}} = S_{\text{before}} - P$$
2. **Audit Posting**:
   $$\exists T_P \in \text{Transactions}(S) \text{ such that } T_P.\text{type} = \text{Debit} \land T_P.\text{amount} = P \land T_P.\text{desc contains payee}$$

---

## 3. Decimal-Safe Arithmetic Architecture

### 3.1 The Floating-Point Hazard
IEEE-754 binary floating-point representations (e.g. standard IEEE double `float` in Python and `number` in JavaScript/TypeScript) cannot accurately represent base-10 fractional decimals.
For example, in standard floating point:
$$0.1 + 0.2 = 0.30000000000000004 \neq 0.3$$
Relying on `==` equality on floats in financial assertions leads to catastrophic false positives or subtle drift.

### 3.2 Python Implementation Standard
In Python, all monetary calculations must strictly utilize `decimal.Decimal`:

```python
from decimal import Decimal, ROUND_HALF_EVEN

# ALWAYS initialize Decimals from string, NEVER from float
balance_before = Decimal("415.50")
amount = Decimal("25.50")
balance_after = balance_before - amount

# Standard banking 2-decimal place quantization
TWO_PLACES = Decimal("0.01")
assert balance_after.quantize(TWO_PLACES, rounding=ROUND_HALF_EVEN) == Decimal("390.00")
```

### 3.3 TypeScript Implementation Standard
In TypeScript, monetary values must be represented using either:
1. **Integer Minor Units (Cents)**:
   ```typescript
   // $25.50 represented as 2550 cents
   const toCents = (dollars: string | number): number => {
     return Math.round(Number(dollars) * 100);
   };
   const fromCents = (cents: number): string => {
     return (cents / 100).toFixed(2);
   };
   ```
2. Or a precise arithmetic helper that quantizes differences to within $\epsilon = 0.0001$.

---

## 4. Invariant Failure Diagnostic Capture

When any invariant check fails during test execution, the framework generates a structured diagnostic dump:

```json
{
  "invariant": "INTER_ACCOUNT_TRANSFER_CONSERVATION",
  "executionId": "trans-exec-8912",
  "sourceAccount": {
    "id": 16785,
    "balanceBefore": "415.50",
    "balanceAfter": "415.50",
    "expectedDebit": "25.50"
  },
  "destinationAccount": {
    "id": 16896,
    "balanceBefore": "100.00",
    "balanceAfter": "125.50",
    "expectedCredit": "25.50"
  },
  "deltaSum": "-25.50",
  "status": "VIOLATION",
  "error": "Source account was not debited; conservation of value violated."
}
```
