"""Investigation of duplicate submission and idempotency capabilities on public demo."""

import uuid
from decimal import Decimal

import pytest

from banking_quality.clients.account_client import AccountApiClient
from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.clients.transaction_client import TransactionApiClient
from banking_quality.clients.transfer_client import TransferApiClient
from banking_quality.factories.customer_factory import CustomerDataFactory


@pytest.fixture
def customer_client() -> CustomerApiClient:
    return CustomerApiClient()


@pytest.fixture
def account_client() -> AccountApiClient:
    return AccountApiClient()


@pytest.fixture
def transfer_client() -> TransferApiClient:
    return TransferApiClient()


@pytest.fixture
def transaction_client() -> TransactionApiClient:
    return TransactionApiClient()


@pytest.mark.boundary
@pytest.mark.transaction
def test_public_demo_duplicate_submission_behavior(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
    transaction_client: TransactionApiClient,
):
    """Investigate duplicate request handling and verify absence of idempotency deduplication in ParaBank.

    Empirical Finding:
    ParaBank lacks idempotency keys or deduplication filters.
    Submitting identical transfer requests with identical Idempotency-Key headers
    results in repeated execution, double-debiting customer balance.
    """
    payload = CustomerDataFactory.create_customer_payload(prefix="dup")
    customer_id = customer_client.register_customer_via_web(payload)
    checking = account_client.get_customer_accounts(customer_id)[0]
    savings = account_client.create_account(customer_id, checking.id, account_type=1)

    s_before = account_client.get_account(checking.id).balance

    IDEMPOTENCY_KEY = f"idem-{uuid.uuid4().hex}"
    TRANSFER_AMOUNT = Decimal("10.00")
    headers = {"Idempotency-Key": IDEMPOTENCY_KEY, "X-Request-ID": IDEMPOTENCY_KEY}

    # 1. First Submission
    resp1 = transfer_client.transfer(checking.id, savings.id, TRANSFER_AMOUNT, headers=headers)
    assert resp1.status_code == 200

    # 2. Second Submission (identical payload and headers)
    resp2 = transfer_client.transfer(checking.id, savings.id, TRANSFER_AMOUNT, headers=headers)
    assert resp2.status_code == 200

    # 3. Observe resulting balance
    s_after = account_client.get_account(checking.id).balance

    # In ParaBank, both executed -> debited 2 * $10.00 = $20.00
    expected_double_debit = s_before - (TRANSFER_AMOUNT * 2)
    assert s_after == expected_double_debit, (
        f"Expected ParaBank to execute both duplicates (balance: {expected_double_debit}), "
        f"observed: {s_after}"
    )

    # 4. Observe that two separate transactions were logged
    txs = transaction_client.get_account_transactions(checking.id)
    matching_debits = [tx for tx in txs if tx.type == "Debit" and tx.amount == TRANSFER_AMOUNT]
    assert len(matching_debits) == 2, "Observed behavior: Exactly 2 separate transactions created"
