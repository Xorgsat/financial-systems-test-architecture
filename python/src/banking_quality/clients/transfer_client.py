"""Transfer API client for moving funds between accounts."""

from decimal import Decimal
from typing import Optional
from requests import Response

from banking_quality.clients.base_client import BaseApiClient
from banking_quality.utilities.logger import get_logger

logger = get_logger("TransferApiClient")


class TransferApiClient(BaseApiClient):
    """Client for executing and evaluating inter-account fund transfers."""

    def transfer(
        self,
        from_account_id: int,
        to_account_id: int,
        amount: Decimal,
        headers: Optional[dict] = None,
        expected_status: Optional[int] = 200,
    ) -> Response:
        """Transfer funds from one account to another."""
        params = {
            "fromAccountId": from_account_id,
            "toAccountId": to_account_id,
            "amount": str(amount),
        }
        return self.post("transfer", params=params, headers=headers, expected_status=expected_status)
