"""Controlled Transaction Simulator test suite.

Validates ACID guarantees, idempotency deduplication, race condition protection,
and deadlock freedom in an isolated, deterministic simulation environment.
"""

from decimal import Decimal
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import pytest

from banking_quality.simulator.engine import (
    ControlledTransactionEngine,
    InsufficientFundsException,
    AccountNotFoundException,
)


@pytest.fixture
def sim_engine() -> ControlledTransactionEngine:
    return ControlledTransactionEngine()


@pytest.mark.controlled
def test_simulator_atomic_rollback_on_insufficient_funds(sim_engine: ControlledTransactionEngine):
    """Verify that transfers exceeding balance abort cleanly without partial debits or credits."""
    sim_engine.create_account(101, 1, Decimal("50.00"))
    sim_engine.create_account(102, 1, Decimal("100.00"))

    with pytest.raises(InsufficientFundsException):
        sim_engine.transfer(from_account_id=101, to_account_id=102, amount=Decimal("75.00"))

    # State must be completely intact
    assert sim_engine.get_balance(101) == Decimal("50.00")
    assert sim_engine.get_balance(102) == Decimal("100.00")
    assert len(sim_engine.ledger) == 0, "No ledger entries should be committed on failed transfer"


@pytest.mark.controlled
def test_simulator_idempotency_deduplication(sim_engine: ControlledTransactionEngine):
    """Verify that duplicate requests with the same idempotency key return cached result without re-executing."""
    sim_engine.create_account(201, 2, Decimal("200.00"))
    sim_engine.create_account(202, 2, Decimal("50.00"))

    IDEM_KEY = "idem-key-transfer-uuid-999"
    TRANSFER_AMT = Decimal("30.00")

    # 1. Initial submission
    res1 = sim_engine.transfer(201, 202, TRANSFER_AMT, idempotency_key=IDEM_KEY)
    assert res1["status"] == "COMMITTED"
    assert res1["idempotency_cached"] == "false"
    tx_id_1 = res1["transaction_id"]

    assert sim_engine.get_balance(201) == Decimal("170.00")
    assert sim_engine.get_balance(202) == Decimal("80.00")

    # 2. Duplicate submission with identical key
    res2 = sim_engine.transfer(201, 202, TRANSFER_AMT, idempotency_key=IDEM_KEY)
    assert res2["status"] == "COMMITTED"
    assert res2["idempotency_cached"] == "true"
    assert res2["transaction_id"] == tx_id_1

    # Balances must NOT be debited a second time
    assert sim_engine.get_balance(201) == Decimal("170.00")
    assert sim_engine.get_balance(202) == Decimal("80.00")
    # Only 2 ledger entries (1 debit, 1 credit)
    assert len(sim_engine.ledger) == 2


@pytest.mark.controlled
@pytest.mark.concurrency
def test_simulator_concurrent_race_condition_balance_protection(sim_engine: ControlledTransactionEngine):
    """Verify that high-concurrency competing transfers strictly enforce balance limits without lost updates."""
    # Source has $100.00. 10 concurrent threads each try to transfer $20.00 ($200.00 total requested).
    sim_engine.create_account(301, 3, Decimal("100.00"))
    sim_engine.create_account(302, 3, Decimal("0.00"))

    success_count = 0
    failure_count = 0
    lock = threading.Lock()

    def attempt_transfer(idx: int):
        nonlocal success_count, failure_count
        try:
            sim_engine.transfer(301, 302, Decimal("20.00"))
            with lock:
                success_count += 1
        except InsufficientFundsException:
            with lock:
                failure_count += 1

    threads = [threading.Thread(target=attempt_transfer, args=(i,)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Exactly 5 transfers ($100 / $20) must succeed, exactly 5 must fail
    assert success_count == 5, f"Expected 5 successful transfers, got {success_count}"
    assert failure_count == 5, f"Expected 5 rejected transfers, got {failure_count}"

    assert sim_engine.get_balance(301) == Decimal("0.00"), "Balance must never drop below 0.00"
    assert sim_engine.get_balance(302) == Decimal("100.00")


@pytest.mark.controlled
@pytest.mark.concurrency
def test_simulator_deadlock_free_bidirectional_transfers(sim_engine: ControlledTransactionEngine):
    """Verify deadlock prevention using strict ordered lock acquisition on bidirectional transfers."""
    sim_engine.create_account(401, 4, Decimal("500.00"))
    sim_engine.create_account(402, 4, Decimal("500.00"))

    def transfer_forward():
        for _ in range(20):
            sim_engine.transfer(401, 402, Decimal("5.00"))

    def transfer_backward():
        for _ in range(20):
            sim_engine.transfer(402, 401, Decimal("5.00"))

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [
            executor.submit(transfer_forward if i % 2 == 0 else transfer_backward)
            for i in range(10)
        ]
        for f in as_completed(futures):
            f.result()  # Ensure none timed out or raised exceptions

    # Combined balance must be strictly conserved ($1000.00)
    bal_1 = sim_engine.get_balance(401)
    bal_2 = sim_engine.get_balance(402)
    assert bal_1 + bal_2 == Decimal("1000.00")
