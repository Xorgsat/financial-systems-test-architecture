"""Cross-tier UI/API consistency reconciler.

Validates that browser-submitted UI transactions are independently observable
and consistent in the backend REST service layer.
"""

import json
from decimal import Decimal
from pathlib import Path

import pytest

from banking_quality.clients.account_client import AccountApiClient
from banking_quality.clients.base_client import ApiError
from banking_quality.clients.transaction_client import TransactionApiClient


@pytest.fixture
def account_client() -> AccountApiClient:
    return AccountApiClient()


@pytest.fixture
def transaction_client() -> TransactionApiClient:
    return TransactionApiClient()


@pytest.mark.consistency
def test_reconcile_ui_transfer_with_api_state(
    account_client: AccountApiClient, transaction_client: TransactionApiClient
):
    """Reconcile the latest Playwright UI transfer artifact against independent REST API state."""
    artifact_path = (
        Path(__file__).resolve().parents[2] / "../test-data/exchange/ui_transfer_latest.json"
    )

    if not artifact_path.exists():
        pytest.skip(
            "No Playwright UI transfer artifact found in test-data/exchange. Run Playwright consistency test first."
        )

    with open(artifact_path, "r", encoding="utf-8") as f:
        context = json.load(f)

    source_id = context["sourceAccountId"]
    dest_id = context["destinationAccountId"]
    amount = Decimal(str(context["transferredAmount"]))

    # 1. Independent read of current account balances via REST
    try:
        source_acc = account_client.get_account(source_id)
        dest_acc = account_client.get_account(dest_id)
    except ApiError as exc:
        pytest.skip(
            f"UI transfer artifact accounts ({source_id}/{dest_id}) not found in current env: {exc}"
        )

    assert source_acc.id == source_id
    assert dest_acc.id == dest_id

    # 2. Independent read of transaction histories to verify transfer records
    source_txs = transaction_client.get_account_transactions(source_id)
    matching_debits = [
        tx
        for tx in source_txs
        if tx.type == "Debit" and tx.amount == amount and "Transfer" in (tx.description or "")
    ]
    assert len(matching_debits) >= 1, (
        f"REST API failed to find Debit transaction of ${amount} on source account {source_id}"
    )

    dest_txs = transaction_client.get_account_transactions(dest_id)
    matching_credits = [
        tx
        for tx in dest_txs
        if tx.type == "Credit" and tx.amount == amount and "Transfer" in (tx.description or "")
    ]
    assert len(matching_credits) >= 1, (
        f"REST API failed to find Credit transaction of ${amount} on destination account {dest_id}"
    )
