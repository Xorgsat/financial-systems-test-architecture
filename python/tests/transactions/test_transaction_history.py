"""Transaction history and audit trail verification tests."""

from decimal import Decimal

import pytest

from banking_quality.clients.account_client import AccountApiClient
from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.clients.transaction_client import TransactionApiClient
from banking_quality.factories.customer_factory import CustomerDataFactory


@pytest.fixture
def customer_client() -> CustomerApiClient:
    return CustomerApiClient()


@pytest.fixture
def account_client() -> AccountApiClient:
    return AccountApiClient()


@pytest.fixture
def transaction_client() -> TransactionApiClient:
    return TransactionApiClient()


@pytest.mark.transaction
def test_account_creation_audit_records(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transaction_client: TransactionApiClient,
):
    """Verify that account creation funding generates symmetric Debit and Credit transaction records."""
    payload = CustomerDataFactory.create_customer_payload(prefix="aud")
    customer_id = customer_client.register_customer_via_web(payload)

    accounts = account_client.get_customer_accounts(customer_id)
    funding_account = accounts[0]

    # Open savings account
    new_account = account_client.create_account(
        customer_id=customer_id,
        from_account_id=funding_account.id,
        account_type=1,
    )

    # 1. Verify funding account has Debit transaction
    funding_txs = transaction_client.get_account_transactions(funding_account.id)
    assert len(funding_txs) >= 1, "Funding account must have at least 1 transaction"
    debit_tx = funding_txs[-1]
    assert debit_tx.accountId == funding_account.id
    assert debit_tx.type == "Debit"
    assert debit_tx.amount == Decimal("100.00")
    assert debit_tx.description == "Funds Transfer Sent"

    # 2. Verify new account has Credit transaction
    new_acc_txs = transaction_client.get_account_transactions(new_account.id)
    assert len(new_acc_txs) == 1, "New account must have exactly 1 opening credit transaction"
    credit_tx = new_acc_txs[0]
    assert credit_tx.accountId == new_account.id
    assert credit_tx.type == "Credit"
    assert credit_tx.amount == Decimal("100.00")
    assert credit_tx.description == "Funds Transfer Received"

    # 3. Verify single transaction retrieval by ID
    single_tx = transaction_client.get_transaction(debit_tx.id)
    assert single_tx.id == debit_tx.id
    assert single_tx.amount == debit_tx.amount


@pytest.mark.transaction
def test_filter_transactions_by_amount(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transaction_client: TransactionApiClient,
):
    """Verify filtering transactions by exact monetary amount."""
    payload = CustomerDataFactory.create_customer_payload(prefix="flt")
    customer_id = customer_client.register_customer_via_web(payload)

    accounts = account_client.get_customer_accounts(customer_id)
    funding_account = accounts[0]

    # Create account (triggers $100.00 transfer)
    account_client.create_account(
        customer_id=customer_id,
        from_account_id=funding_account.id,
        account_type=1,
    )

    # Query by amount $100.00
    filtered = transaction_client.get_transactions_by_amount(funding_account.id, Decimal("100.00"))
    assert len(filtered) >= 1
    for tx in filtered:
        assert tx.amount == Decimal("100.00")
