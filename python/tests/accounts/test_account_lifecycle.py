"""Account lifecycle, creation, and financial invariant verification tests."""

from decimal import Decimal

import pytest

from banking_quality.clients.account_client import AccountApiClient
from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.factories.customer_factory import CustomerDataFactory


@pytest.fixture
def customer_client() -> CustomerApiClient:
    return CustomerApiClient()


@pytest.fixture
def account_client() -> AccountApiClient:
    return AccountApiClient()


@pytest.mark.account
@pytest.mark.smoke
def test_initial_account_provisioned_on_registration(
    customer_client: CustomerApiClient, account_client: AccountApiClient
):
    """Verify that every registered customer receives an initial CHECKING account with positive balance."""
    payload = CustomerDataFactory.create_customer_payload(prefix="ini")
    customer_id = customer_client.register_customer_via_web(payload)

    accounts = account_client.get_customer_accounts(customer_id)
    assert len(accounts) >= 1, "Customer must have at least one provisioned account"

    initial_acc = accounts[0]
    assert initial_acc.customerId == customer_id
    assert initial_acc.type == "CHECKING"
    assert initial_acc.balance > Decimal("0.00"), "Opening balance must be positive"


@pytest.mark.account
@pytest.mark.transaction
def test_open_savings_account_funding_invariant(
    customer_client: CustomerApiClient, account_client: AccountApiClient
):
    """Verify financial invariant when opening a new account with opening deposit.

    Invariant:
    - S_after = S_before - $100.00
    - N_after = $100.00
    - Total_after = Total_before
    """
    payload = CustomerDataFactory.create_customer_payload(prefix="sav")
    customer_id = customer_client.register_customer_via_web(payload)

    # 1. Inspect source account before opening new product
    initial_accounts = account_client.get_customer_accounts(customer_id)
    funding_account = initial_accounts[0]
    funding_balance_before = funding_account.balance

    # 2. Open new SAVINGS account (Type 1) funded from initial account
    OPENING_DEPOSIT = Decimal("100.00")
    new_account = account_client.create_account(
        customer_id=customer_id,
        from_account_id=funding_account.id,
        account_type=1,
    )
    assert new_account.id > 0
    assert new_account.type == "SAVINGS"

    # 3. Independent read of all customer accounts post-creation
    updated_accounts = account_client.get_customer_accounts(customer_id)
    assert len(updated_accounts) == 2, "Customer must now possess exactly 2 accounts"

    updated_funding = account_client.get_account(funding_account.id)
    updated_new = account_client.get_account(new_account.id)

    # 4. Strict decimal invariant assertions
    assert updated_funding.balance == funding_balance_before - OPENING_DEPOSIT, (
        f"Funding account {funding_account.id} was not debited by {OPENING_DEPOSIT}. "
        f"Before: {funding_balance_before}, After: {updated_funding.balance}"
    )
    assert updated_new.balance == OPENING_DEPOSIT, (
        f"New account {new_account.id} did not receive opening deposit {OPENING_DEPOSIT}. "
        f"Current: {updated_new.balance}"
    )
    assert updated_funding.balance + updated_new.balance == funding_balance_before, (
        "Conservation of aggregate customer balance violated"
    )


@pytest.mark.account
@pytest.mark.negative
def test_get_non_existent_account(account_client: AccountApiClient):
    """Verify that querying a non-existent account ID returns 400 Bad Request."""
    resp = account_client.get("accounts/99999999", expected_status=None)
    assert resp.status_code == 400
    assert "Could not find account" in resp.text
