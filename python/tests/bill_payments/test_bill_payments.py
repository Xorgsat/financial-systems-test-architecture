"""Bill payment tests verifying payee disbursement and payer debit invariants."""

from decimal import Decimal

import pytest

from banking_quality.clients.account_client import AccountApiClient
from banking_quality.clients.billpay_client import BillPayApiClient
from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.clients.transaction_client import TransactionApiClient
from banking_quality.factories.customer_factory import CustomerDataFactory
from banking_quality.validators.invariant_validator import FinancialInvariantValidator


@pytest.fixture
def customer_client() -> CustomerApiClient:
    return CustomerApiClient()


@pytest.fixture
def account_client() -> AccountApiClient:
    return AccountApiClient()


@pytest.fixture
def billpay_client() -> BillPayApiClient:
    return BillPayApiClient()


@pytest.fixture
def transaction_client() -> TransactionApiClient:
    return TransactionApiClient()


@pytest.mark.billpay
@pytest.mark.transaction
@pytest.mark.smoke
def test_valid_bill_payment_debits_payer_account(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    billpay_client: BillPayApiClient,
    transaction_client: TransactionApiClient,
):
    """Verify that a valid bill payment reduces payer balance and creates ledger entry."""
    # 1. Register customer
    payload = CustomerDataFactory.create_customer_payload(prefix="bpl")
    customer_id = customer_client.register_customer_via_web(payload)
    payer_account = account_client.get_customer_accounts(customer_id)[0]

    # 2. Capture balance before
    balance_before = account_client.get_account(payer_account.id).balance

    # 3. Submit Bill Payment
    PAYMENT_AMOUNT = Decimal("45.00")
    payee_data = {
        "name": "State Electric Utility",
        "address": {
            "street": "500 Energy Way",
            "city": "Power City",
            "state": "IL",
            "zipCode": "60601",
        },
        "phoneNumber": "312-555-0188",
        "accountNumber": 12345678,
    }

    result = billpay_client.pay_bill(
        account_id=payer_account.id,
        amount=PAYMENT_AMOUNT,
        payee_data=payee_data,
        expected_status=200,
    )

    assert result.payeeName == payee_data["name"]
    assert result.amount == PAYMENT_AMOUNT
    assert result.accountId == payer_account.id

    # 4. Independent read of resulting balance
    balance_after = account_client.get_account(payer_account.id).balance

    FinancialInvariantValidator.validate_billpay_invariants(
        account_id=payer_account.id,
        balance_before=balance_before,
        balance_after=balance_after,
        amount=PAYMENT_AMOUNT,
    )

    # 5. Verify transaction audit record
    txs = transaction_client.get_account_transactions(payer_account.id)
    last_tx = txs[-1]
    assert last_tx.type == "Debit"
    assert last_tx.amount == PAYMENT_AMOUNT
    assert payee_data["name"] in (last_tx.description or "")


@pytest.mark.billpay
@pytest.mark.negative
def test_bill_payment_with_invalid_account(billpay_client: BillPayApiClient):
    """Verify that submitting bill payment for non-existent account returns error status."""
    payee_data = {
        "name": "Invalid Account Payee",
        "address": {"street": "1 St", "city": "City", "state": "NY", "zipCode": "10001"},
        "phoneNumber": "555-1234",
        "accountNumber": 99999,
    }
    resp = billpay_client.post(
        "billpay",
        params={"accountId": 99999999, "amount": "25.00"},
        json_data=payee_data,
        expected_status=None,
    )
    assert resp.status_code in (400, 404, 500)


@pytest.mark.billpay
@pytest.mark.boundary
def test_bill_payment_zero_amount(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    billpay_client: BillPayApiClient,
):
    """Investigate bill payment submission with zero monetary amount ($0.00)."""
    payload = CustomerDataFactory.create_customer_payload(prefix="bpz")
    customer_id = customer_client.register_customer_via_web(payload)
    payer = account_client.get_customer_accounts(customer_id)[0]

    payee_data = {
        "name": "Zero Amount Utility",
        "address": {"street": "1 Main St", "city": "City", "state": "CA", "zipCode": "90210"},
        "phoneNumber": "555-0000",
        "accountNumber": 11112222,
    }

    result = billpay_client.pay_bill(
        account_id=payer.id,
        amount=Decimal("0.00"),
        payee_data=payee_data,
        expected_status=200,
    )
    assert result.amount == Decimal("0.00")
