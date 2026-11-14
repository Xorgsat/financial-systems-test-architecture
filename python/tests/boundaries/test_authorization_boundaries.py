"""Authorization boundary and security posture tests on REST layer."""

import pytest
import requests

from banking_quality.clients.account_client import AccountApiClient
from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.clients.transfer_client import TransferApiClient
from banking_quality.config import settings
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


@pytest.mark.security
def test_unauthenticated_customer_pii_harvesting_risk(
    customer_client: CustomerApiClient,
):
    """Verify and document security vulnerability: Customer PII (SSN, Address) is accessible unauthenticated."""
    payload = CustomerDataFactory.create_customer_payload(prefix="sec")
    customer_id = customer_client.register_customer_via_web(payload)

    # Use a bare requests session with NO cookies and NO auth headers
    bare_session = requests.Session()
    resp = bare_session.get(
        f"{settings.api_base_url}/customers/{customer_id}",
        headers={"Accept": "application/json"},
        timeout=settings.request_timeout,
    )

    # Observed Vulnerability: Endpoint returns HTTP 200 with full PII
    assert resp.status_code == 200, (
        "Vulnerability confirmed: REST endpoint requires zero authentication"
    )
    data = resp.json()
    assert "ssn" in data, "Vulnerability confirmed: Unauthenticated caller can extract SSN"
    assert data["ssn"] == payload["ssn"]


@pytest.mark.security
def test_unauthenticated_fund_transfer_execution_risk(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Verify and document security vulnerability: Fund transfers can be initiated by unauthenticated callers."""
    payload = CustomerDataFactory.create_customer_payload(prefix="sct")
    customer_id = customer_client.register_customer_via_web(payload)
    checking = account_client.get_customer_accounts(customer_id)[0]
    savings = account_client.create_account(customer_id, checking.id, account_type=1)

    # Execute transfer with bare session (NO session cookies, NO auth tokens)
    bare_session = requests.Session()
    resp = bare_session.post(
        f"{settings.api_base_url}/transfer",
        params={"fromAccountId": checking.id, "toAccountId": savings.id, "amount": "5.00"},
        timeout=settings.request_timeout,
    )

    # Observed Vulnerability: Server executes mutation without authenticating caller
    assert resp.status_code == 200, (
        "Vulnerability confirmed: Fund transfer executed without authentication"
    )


@pytest.mark.security
def test_cross_customer_account_enumeration_vulnerability(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
):
    """Verify absence of multi-tenant authorization boundaries: Customer A can inspect Customer B's account."""
    payload_a = CustomerDataFactory.create_customer_payload(prefix="usra")
    id_a = customer_client.register_customer_via_web(payload_a)
    _ = account_client.get_customer_accounts(id_a)[0]

    payload_b = CustomerDataFactory.create_customer_payload(prefix="usrb")
    id_b = customer_client.register_customer_via_web(payload_b)
    account_b = account_client.get_customer_accounts(id_b)[0]

    # Use a bare session representing Customer A querying Customer B's account
    bare_session = requests.Session()
    resp = bare_session.get(
        f"{settings.api_base_url}/accounts/{account_b.id}",
        headers={"Accept": "application/json"},
        timeout=settings.request_timeout,
    )

    # Observed Vulnerability: Returns HTTP 200 with Customer B's balance
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == account_b.id
    assert data["customerId"] == id_b
