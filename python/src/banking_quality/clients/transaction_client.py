"""Transaction retrieval and audit inspection API client."""

from decimal import Decimal

from banking_quality.clients.base_client import BaseApiClient
from banking_quality.models.entities import Transaction
from banking_quality.utilities.logger import get_logger

logger = get_logger("TransactionApiClient")


class TransactionApiClient(BaseApiClient):
    """Client for retrieving transaction records and ledger histories."""

    def get_account_transactions(
        self, account_id: int, expected_status: int = 200
    ) -> list[Transaction]:
        """Retrieve all transactions associated with an account."""
        resp = self.get(f"accounts/{account_id}/transactions", expected_status=expected_status)
        raw_list = resp.json()
        return [Transaction.model_validate(item) for item in raw_list]

    def get_transaction(self, transaction_id: int, expected_status: int = 200) -> Transaction:
        """Retrieve a specific transaction by transaction ID."""
        resp = self.get(f"transactions/{transaction_id}", expected_status=expected_status)
        return Transaction.model_validate(resp.json())

    def get_transactions_by_amount(
        self, account_id: int, amount: Decimal, expected_status: int = 200
    ) -> list[Transaction]:
        """Filter transactions for an account by exact monetary amount."""
        resp = self.get(
            f"accounts/{account_id}/transactions/amount/{amount}", expected_status=expected_status
        )
        raw_list = resp.json()
        return [Transaction.model_validate(item) for item in raw_list]
