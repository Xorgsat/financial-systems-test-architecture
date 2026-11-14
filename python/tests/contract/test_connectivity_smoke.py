"""Smoke tests verifying baseline connectivity and API contract availability."""

import pytest
import requests

from banking_quality.clients.base_client import BaseApiClient
from banking_quality.config import settings
from banking_quality.models.entities import Customer


@pytest.mark.smoke
@pytest.mark.contract
def test_parabank_web_endpoint_reachable():
    """Verify that ParaBank primary web portal responds with HTTP 200/302."""
    response = requests.get(
        settings.base_url, timeout=settings.request_timeout, allow_redirects=True
    )
    assert response.status_code == 200, f"ParaBank portal returned status {response.status_code}"
    assert "ParaBank" in response.text, "ParaBank branding missing from web portal response"


@pytest.mark.smoke
@pytest.mark.contract
def test_openapi_specification_accessible(api_client: BaseApiClient):
    """Verify that the official OpenAPI 3.0.1 specification is reachable and valid JSON."""
    response = api_client.get("openapi.json", expected_status=200)
    data = response.json()
    assert data.get("openapi", "").startswith("3.0"), "OpenAPI specification must be version 3.0+"
    assert data.get("info", {}).get("title") == "The ParaBank REST API"
    assert "/transfer" in data.get("paths", {}), (
        "Expected path /transfer missing from OpenAPI paths"
    )


@pytest.mark.smoke
@pytest.mark.contract
def test_api_login_smoke(api_client: BaseApiClient, demo_credentials):
    """Verify that demo credentials can successfully authenticate and return valid Customer schema."""
    username = demo_credentials["username"]
    password = demo_credentials["password"]
    response = api_client.get(f"login/{username}/{password}", expected_status=200)

    customer_data = response.json()
    customer = Customer.model_validate(customer_data)
    assert customer.id > 0, "Customer ID must be a positive integer"
    assert customer.firstName != "", "Customer first name must not be empty"
    assert customer.address.street != "", "Customer address street must not be empty"
