"""Low-volume, responsible concurrency experiments on public demonstration infrastructure."""

from decimal import Decimal
import threading
from concurrent.futures import ThreadPoolExecutor
import pytest
from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.clients.account_client import AccountApiClient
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


@pytest.mark.concurrency
def test_low_volume_concurrent_balance_read_during_transfer(
    customer_client: CustomerApiClient,
    account_client: AccountApiClient,
    transfer_client: TransferApiClient,
):
    """Execute a low-volume (2-thread) concurrent read and transfer to verify non-blocking reads."""
    payload = CustomerDataFactory.create_customer_payload(prefix="cnc")
    customer_id = customer_client.register_customer_via_web(payload)
    checking = account_client.get_customer_accounts(customer_id)[0]
    savings = account_client.create_account(customer_id, checking.id, account_type=1)

    read_results = []
    transfer_status = []

    def perform_transfer():
        resp = transfer_client.transfer(checking.id, savings.id, Decimal("5.00"))
        transfer_status.append(resp.status_code)

    def perform_read():
        acc = account_client.get_account(checking.id)
        read_results.append(acc.balance)

    with ThreadPoolExecutor(max_workers=2) as executor:
        f1 = executor.submit(perform_transfer)
        f2 = executor.submit(perform_read)
        f1.result()
        f2.result()

    assert transfer_status == [200], "Concurrent transfer should succeed"
    assert len(read_results) == 1, "Concurrent read should resolve"
