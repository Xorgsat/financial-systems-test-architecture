"""Bill payment API client for disbursements to external payees."""

from decimal import Decimal
from typing import Any

from banking_quality.clients.base_client import BaseApiClient
from banking_quality.models.entities import BillPayResult
from banking_quality.utilities.logger import get_logger

logger = get_logger("BillPayApiClient")


class BillPayApiClient(BaseApiClient):
    """Client for executing bill payments via REST API."""

    def pay_bill(
        self,
        account_id: int,
        amount: Decimal,
        payee_data: dict[str, Any],
        expected_status: int | None = 200,
    ) -> BillPayResult:
        """Execute a bill payment from an account to an external payee."""
        params = {
            "accountId": account_id,
            "amount": str(amount),
        }
        resp = self.post(
            "billpay", params=params, json_data=payee_data, expected_status=expected_status
        )
        return BillPayResult.model_validate(resp.json())
