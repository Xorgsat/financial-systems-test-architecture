"""Negative authentication and customer access test scenarios."""

import pytest

from banking_quality.clients.customer_client import CustomerApiClient


@pytest.fixture
def customer_client() -> CustomerApiClient:
    return CustomerApiClient()


@pytest.mark.negative
@pytest.mark.security
def test_login_with_incorrect_password(customer_client: CustomerApiClient):
    """Verify that submitting an invalid password via REST returns HTTP 400 Bad Request."""
    resp = customer_client.login_api("john", "definitely_wrong_password", expected_status=None)
    assert resp.status_code == 400, f"Expected 400 Bad Request, got {resp.status_code}"
    assert "Invalid username and/or password" in resp.text


@pytest.mark.negative
@pytest.mark.security
def test_login_with_non_existent_username(customer_client: CustomerApiClient):
    """Verify that submitting an unknown username via REST returns HTTP 400 Bad Request."""
    resp = customer_client.login_api("ghost_user_no_exist", "password123", expected_status=None)
    assert resp.status_code == 400, f"Expected 400 Bad Request, got {resp.status_code}"
    assert "Invalid username and/or password" in resp.text


@pytest.mark.negative
@pytest.mark.boundary
def test_query_non_existent_customer_id(customer_client: CustomerApiClient):
    """Verify behavior when querying a non-existent customer ID."""
    resp = customer_client.get("customers/999999999")
    # ParaBank returns 400 Bad Request or empty response for unknown customer IDs
    assert resp.status_code in (400, 404), (
        f"Expected 400 or 404 for unknown customer, got {resp.status_code}"
    )


@pytest.mark.negative
@pytest.mark.boundary
def test_query_malformed_customer_id(customer_client: CustomerApiClient):
    """Verify behavior when passing negative or malformed customer IDs."""
    resp = customer_client.get("customers/-1")
    assert resp.status_code in (400, 404), (
        f"Expected client error 400/404 for negative ID, got {resp.status_code}"
    )
