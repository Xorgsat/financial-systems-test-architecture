"""Account management API client for balances, creation, and cash operations."""

from decimal import Decimal
from typing import List, Optional
from requests import Response

from banking_quality.clients.base_client import BaseApiClient
from banking_quality.models.entities import Account
from banking_quality.utilities.logger import get_logger

logger = get_logger("AccountApiClient")


class AccountApiClient(BaseApiClient):
    """Client for managing banking accounts via REST API."""

    def get_customer_accounts(self, customer_id: int, expected_status: int = 200) -> List[Account]:
        """Retrieve all accounts belonging to a customer."""
        resp = self.get(f"customers/{customer_id}/accounts", expected_status=expected_status)
        raw_list = resp.json()
        return [Account.model_validate(item) for item in raw_list]

    def get_account(self, account_id: int, expected_status: int = 200) -> Account:
        """Retrieve a specific account by its account ID."""
        resp = self.get(f"accounts/{account_id}", expected_status=expected_status)
        return Account.model_validate(resp.json())

    def create_account(
        self,
        customer_id: int,
        from_account_id: int,
        account_type: int = 1,  # 0: CHECKING, 1: SAVINGS
        expected_status: int = 200,
    ) -> Account:
        """Open a new account funded from an existing account."""
        params = {
            "customerId": customer_id,
            "newAccountType": account_type,
            "fromAccountId": from_account_id,
        }
        resp = self.post("createAccount", params=params, expected_status=expected_status)
        return Account.model_validate(resp.json())

    def deposit(self, account_id: int, amount: Decimal, expected_status: int = 200) -> Response:
        """Deposit funds into an account."""
        params = {
            "accountId": account_id,
            "amount": str(amount),
        }
        return self.post("deposit", params=params, expected_status=expected_status)

    def withdraw(self, account_id: int, amount: Decimal, expected_status: int = 200) -> Response:
        """Withdraw funds from an account."""
        params = {
            "accountId": account_id,
            "amount": str(amount),
        }
        return self.post("withdraw", params=params, expected_status=expected_status)
