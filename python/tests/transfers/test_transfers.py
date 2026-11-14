"""Fund transfer tests enforcing financial state invariants and investigating edge behaviors."""

from decimal import Decimal

import pytest

from banking_quality.clients.account_client import AccountApiClient
from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.clients.transaction_client import TransactionApiClient
from banking_quality.clients.transfer_client import TransferApiClient
from banking_quality.factories.customer_factory import CustomerDataFactory
from banking_quality.validators.invariant_validator import FinancialInvariantValidator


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


@pytest.mark.transfer
@pytest.mark.transaction
@pytest.mark.smoke
def test_inter_account_transfer_conservation_of_value(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
    transaction_client: TransactionApiClient,
):
    """Verify standard inter-account transfer satisfies conservation of value and updates ledgers."""
    # 1. Setup isolated customer with checking and savings accounts
    payload = CustomerDataFactory.create_customer_payload(prefix="txf")
    customer_id = customer_client.register_customer_via_web(payload)
    accounts = account_client.get_customer_accounts(customer_id)
    checking_acc = accounts[0]

    savings_acc = account_client.create_account(
        customer_id=customer_id,
        from_account_id=checking_acc.id,
        account_type=1,
    )

    # 2. Capture baseline balances before transfer
    source_before = account_client.get_account(checking_acc.id).balance
    dest_before = account_client.get_account(savings_acc.id).balance

    # 3. Execute transfer of $25.50
    TRANSFER_AMOUNT = Decimal("25.50")
    resp = transfer_client.transfer(
        from_account_id=checking_acc.id,
        to_account_id=savings_acc.id,
        amount=TRANSFER_AMOUNT,
        expected_status=200,
    )
    assert f"Successfully transferred ${TRANSFER_AMOUNT}" in resp.text

    # 4. Independent read of resulting account states
    source_after = account_client.get_account(checking_acc.id).balance
    dest_after = account_client.get_account(savings_acc.id).balance

    # 5. Invariant assertion
    FinancialInvariantValidator.validate_transfer_invariants(
        source_id=checking_acc.id,
        source_before=source_before,
        source_after=source_after,
        destination_id=savings_acc.id,
        destination_before=dest_before,
        destination_after=dest_after,
        amount=TRANSFER_AMOUNT,
    )

    # 6. Verify symmetric audit transaction entries
    source_txs = transaction_client.get_account_transactions(checking_acc.id)
    dest_txs = transaction_client.get_account_transactions(savings_acc.id)

    last_debit = source_txs[-1]
    assert last_debit.type == "Debit"
    assert last_debit.amount == TRANSFER_AMOUNT
    assert last_debit.description == "Funds Transfer Sent"

    last_credit = dest_txs[-1]
    assert last_credit.type == "Credit"
    assert last_credit.amount == TRANSFER_AMOUNT
    assert last_credit.description == "Funds Transfer Received"


@pytest.mark.transfer
@pytest.mark.boundary
def test_transfer_minimum_boundary_amount(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Verify transferring smallest legal monetary currency unit: 1 cent ($0.01)."""
    payload = CustomerDataFactory.create_customer_payload(prefix="bnd")
    customer_id = customer_client.register_customer_via_web(payload)
    accounts = account_client.get_customer_accounts(customer_id)
    checking = accounts[0]
    savings = account_client.create_account(customer_id, checking.id, account_type=1)

    s_before = account_client.get_account(checking.id).balance
    d_before = account_client.get_account(savings.id).balance

    ONE_CENT = Decimal("0.01")
    transfer_client.transfer(checking.id, savings.id, ONE_CENT)

    s_after = account_client.get_account(checking.id).balance
    d_after = account_client.get_account(savings.id).balance

    FinancialInvariantValidator.validate_transfer_invariants(
        checking.id, s_before, s_after, savings.id, d_before, d_after, ONE_CENT
    )


@pytest.mark.transfer
@pytest.mark.negative
def test_transfer_with_non_existent_source_account(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Verify that attempting to transfer from a non-existent account returns 400 Bad Request."""
    payload = CustomerDataFactory.create_customer_payload(prefix="nes")
    customer_id = customer_client.register_customer_via_web(payload)
    valid_acc = account_client.get_customer_accounts(customer_id)[0]

    resp = transfer_client.transfer(
        from_account_id=99999999,
        to_account_id=valid_acc.id,
        amount=Decimal("10.00"),
        expected_status=None,
    )
    assert resp.status_code == 400
    assert "Could not find account" in resp.text


@pytest.mark.transfer
@pytest.mark.negative
def test_transfer_overdraft_behavior_investigation(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Investigate overdraft behavior when transfer exceeds available balance.

    Defect Documentation:
    ParaBank permits uncollateralized overdrafts, debiting accounts to negative balances.
    """
    payload = CustomerDataFactory.create_customer_payload(prefix="ovd")
    customer_id = customer_client.register_customer_via_web(payload)
    checking = account_client.get_customer_accounts(customer_id)[0]
    savings = account_client.create_account(customer_id, checking.id, account_type=1)

    checking_balance = account_client.get_account(checking.id).balance
    EXCESSIVE_AMOUNT = checking_balance + Decimal("5000.00")

    # In a production bank, this must fail with 422 or domain error.
    # In ParaBank, observe that it executes and drives balance negative.
    resp = transfer_client.transfer(checking.id, savings.id, EXCESSIVE_AMOUNT, expected_status=200)
    assert resp.status_code == 200

    after_checking = account_client.get_account(checking.id)
    assert after_checking.balance < Decimal("0.00"), (
        "Observed defect: account balance went negative"
    )


@pytest.mark.transfer
@pytest.mark.boundary
def test_transfer_zero_amount(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Investigate behavior when transferring $0.00."""
    payload = CustomerDataFactory.create_customer_payload(prefix="zer")
    customer_id = customer_client.register_customer_via_web(payload)
    checking = account_client.get_customer_accounts(customer_id)[0]
    savings = account_client.create_account(customer_id, checking.id, account_type=1)

    s_before = account_client.get_account(checking.id).balance
    d_before = account_client.get_account(savings.id).balance

    resp = transfer_client.transfer(checking.id, savings.id, Decimal("0.00"))
    assert resp.status_code == 200

    s_after = account_client.get_account(checking.id).balance
    d_after = account_client.get_account(savings.id).balance
    assert s_after == s_before
    assert d_after == d_before


@pytest.mark.transfer
@pytest.mark.negative
def test_transfer_negative_amount_inversion(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Investigate defect: Transferring a negative amount reverses debit/credit direction."""
    payload = CustomerDataFactory.create_customer_payload(prefix="neg")
    customer_id = customer_client.register_customer_via_web(payload)
    checking = account_client.get_customer_accounts(customer_id)[0]
    savings = account_client.create_account(customer_id, checking.id, account_type=1)

    resp = transfer_client.transfer(checking.id, savings.id, Decimal("-15.00"), expected_status=200)
    assert resp.status_code == 200
    assert "Successfully transferred $-15.00" in resp.text


@pytest.mark.transfer
@pytest.mark.negative
def test_transfer_same_source_and_destination(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Investigate self-transfer: transferring from account to itself."""
    payload = CustomerDataFactory.create_customer_payload(prefix="sam")
    customer_id = customer_client.register_customer_via_web(payload)
    checking = account_client.get_customer_accounts(customer_id)[0]

    resp = transfer_client.transfer(checking.id, checking.id, Decimal("10.00"))
    assert resp.status_code == 200
