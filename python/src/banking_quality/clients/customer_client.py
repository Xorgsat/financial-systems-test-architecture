"""Customer and authentication API client."""

from typing import Any

from requests import Response

from banking_quality.clients.base_client import ApiError, BaseApiClient, RateLimitError
from banking_quality.config import settings
from banking_quality.models.entities import Customer
from banking_quality.utilities.logger import get_logger

logger = get_logger("CustomerApiClient")


class CustomerApiClient(BaseApiClient):
    """Client for customer retrieval, updates, authentication, and web registration."""

    def login_api(self, username: str, password: str, expected_status: int = 200) -> Response:
        """Authenticate via REST API endpoint GET /login/{username}/{password}."""
        return self.get(f"login/{username}/{password}", expected_status=expected_status)

    def get_customer(self, customer_id: int, expected_status: int = 200) -> Customer:
        """Retrieve customer entity by ID."""
        resp = self.get(f"customers/{customer_id}", expected_status=expected_status)
        return Customer.model_validate(resp.json())

    def update_customer(
        self,
        customer_id: int,
        first_name: str,
        last_name: str,
        street: str,
        city: str,
        state: str,
        zip_code: str,
        phone_number: str,
        ssn: str,
        username: str,
        password: str,
        expected_status: int = 200,
    ) -> Response:
        """Update customer details via POST /customers/update/{customerId}."""
        params = {
            "firstName": first_name,
            "lastName": last_name,
            "street": street,
            "city": city,
            "state": state,
            "zipCode": zip_code,
            "phoneNumber": phone_number,
            "ssn": ssn,
            "username": username,
            "password": password,
        }
        return self.post(
            f"customers/update/{customer_id}", params=params, expected_status=expected_status
        )

    def register_customer_via_web(self, customer_data: dict[str, Any]) -> int:
        """Register a new customer via web form and return customer ID."""
        # 1. Access register.htm to initialize Spring session bean
        reg_url = f"{settings.base_url}/register.htm"
        get_resp = self.session.get(reg_url, timeout=self.timeout)
        if get_resp.status_code == 429:
            retry_after_str = get_resp.headers.get("Retry-After")
            retry_after = (
                int(retry_after_str) if retry_after_str and retry_after_str.isdigit() else None
            )
            raise RateLimitError(
                f"Rate limited (HTTP 429) loading register.htm. Retry-After: {retry_after}s.",
                response_text=get_resp.text,
                retry_after=retry_after,
            )
        if get_resp.status_code != 200:
            raise ApiError(f"Failed to load register.htm: {get_resp.status_code}")

        # 2. Submit customer registration form
        form_payload = {
            "customer.firstName": customer_data["firstName"],
            "customer.lastName": customer_data["lastName"],
            "customer.address.street": customer_data["street"],
            "customer.address.city": customer_data["city"],
            "customer.address.state": customer_data["state"],
            "customer.address.zipCode": customer_data["zipCode"],
            "customer.phoneNumber": customer_data["phoneNumber"],
            "customer.ssn": customer_data["ssn"],
            "customer.username": customer_data["username"],
            "customer.password": customer_data["password"],
            "repeatedPassword": customer_data.get("repeatedPassword", customer_data["password"]),
        }

        post_resp = self.session.post(
            reg_url,
            data=form_payload,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=self.timeout,
        )

        if "Your account was created successfully" not in post_resp.text:
            raise ApiError(f"Registration failed: {post_resp.text[:300]}")

        # 3. Log in via REST to retrieve generated customer ID
        login_resp = self.login_api(customer_data["username"], customer_data["password"])
        customer_obj = login_resp.json()
        customer_id = int(customer_obj["id"])
        logger.info(
            f"Registered fresh test customer: ID {customer_id}, username: {customer_data['username']}"
        )
        return customer_id
