"""Controlled Banking Transaction Simulator.

Provides an isolated, in-memory ACID transaction engine to validate advanced financial
guarantees (strict balance checks, atomicity, idempotency, concurrent race safety)
that cannot be evaluated on the public demonstration environment.
"""

from decimal import Decimal, ROUND_HALF_EVEN
import threading
from typing import Dict, List, Optional
from dataclasses import dataclass, field
import uuid
import time


class InsufficientFundsException(Exception):
    """Raised when an account lacks sufficient liquid balance for an operation."""


class DuplicateRequestException(Exception):
    """Raised when an idempotency conflict occurs."""


class AccountNotFoundException(Exception):
    """Raised when an account does not exist in the ledger."""


@dataclass
class SimulatedAccount:
    id: int
    customer_id: int
    account_type: str
    balance: Decimal
    lock: threading.Lock = field(default_factory=threading.Lock)


@dataclass
class LedgerEntry:
    id: str
    account_id: int
    entry_type: str  # DEBIT | CREDIT
    amount: Decimal
    timestamp: float
    description: str
    status: str  # COMMITTED | ROLLED_BACK


@dataclass
class IdempotencyRecord:
    key: str
    transaction_id: str
    response_payload: Dict[str, str]
    created_at: float


class ControlledTransactionEngine:
    """In-memory thread-safe ACID banking engine with double-entry ledger."""

    TWO_PLACES = Decimal("0.01")

    def __init__(self) -> None:
        self.accounts: Dict[int, SimulatedAccount] = {}
        self.ledger: List[LedgerEntry] = []
        self.idempotency_store: Dict[str, IdempotencyRecord] = {}
        self._global_lock = threading.Lock()

    def _quantize(self, amount: Decimal) -> Decimal:
        return amount.quantize(self.TWO_PLACES, rounding=ROUND_HALF_EVEN)

    def create_account(
        self, account_id: int, customer_id: int, initial_balance: Decimal, account_type: str = "CHECKING"
    ) -> SimulatedAccount:
        """Provision a simulated account with baseline balance."""
        with self._global_lock:
            if account_id in self.accounts:
                raise ValueError(f"Account {account_id} already exists")
            acc = SimulatedAccount(
                id=account_id,
                customer_id=customer_id,
                account_type=account_type,
                balance=self._quantize(initial_balance),
            )
            self.accounts[account_id] = acc
            return acc

    def get_balance(self, account_id: int) -> Decimal:
        """Retrieve current balance with read lock."""
        if account_id not in self.accounts:
            raise AccountNotFoundException(f"Account {account_id} not found")
        acc = self.accounts[account_id]
        with acc.lock:
            return acc.balance

    def transfer(
        self,
        from_account_id: int,
        to_account_id: int,
        amount: Decimal,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, str]:
        """Execute an atomic inter-account transfer with strict locking and idempotency."""
        amt = self._quantize(amount)
        if amt <= Decimal("0.00"):
            raise ValueError(f"Transfer amount must be strictly positive, got {amt}")

        if from_account_id == to_account_id:
            raise ValueError("Source and destination accounts must be distinct")

        # 1. Idempotency Check
        if idempotency_key:
            with self._global_lock:
                if idempotency_key in self.idempotency_store:
                    record = self.idempotency_store[idempotency_key]
                    return {
                        **record.response_payload,
                        "idempotency_cached": "true",
                    }

        # 2. Acquire locks in strict account ID order to prevent deadlocks
        if from_account_id not in self.accounts or to_account_id not in self.accounts:
            raise AccountNotFoundException("Source or destination account missing")

        first_id, second_id = sorted([from_account_id, to_account_id])
        first_acc = self.accounts[first_id]
        second_acc = self.accounts[second_id]

        tx_id = f"tx_{uuid.uuid4().hex[:12]}"
        now = time.time()

        with first_acc.lock:
            with second_acc.lock:
                from_acc = self.accounts[from_account_id]
                to_acc = self.accounts[to_account_id]

                # 3. Strict Available Balance Validation (NO UNCHECKED OVERDRAFT)
                if from_acc.balance < amt:
                    raise InsufficientFundsException(
                        f"Account {from_account_id} has balance {from_acc.balance}, "
                        f"cannot debit {amt}"
                    )

                # 4. Atomic Mutation
                from_acc.balance -= amt
                to_acc.balance += amt

                # 5. Double-entry immutable ledger
                debit_entry = LedgerEntry(
                    id=f"{tx_id}_deb",
                    account_id=from_account_id,
                    entry_type="DEBIT",
                    amount=amt,
                    timestamp=now,
                    description=f"Transfer to #{to_account_id}",
                    status="COMMITTED",
                )
                credit_entry = LedgerEntry(
                    id=f"{tx_id}_crd",
                    account_id=to_account_id,
                    entry_type="CREDIT",
                    amount=amt,
                    timestamp=now,
                    description=f"Transfer from #{from_account_id}",
                    status="COMMITTED",
                )
                self.ledger.extend([debit_entry, credit_entry])

                payload = {
                    "transaction_id": tx_id,
                    "from_account_id": str(from_account_id),
                    "to_account_id": str(to_account_id),
                    "amount": str(amt),
                    "status": "COMMITTED",
                    "idempotency_cached": "false",
                }

                # 6. Record Idempotency Key
                if idempotency_key:
                    with self._global_lock:
                        self.idempotency_store[idempotency_key] = IdempotencyRecord(
                            key=idempotency_key,
                            transaction_id=tx_id,
                            response_payload=payload,
                            created_at=now,
                        )

                return payload
