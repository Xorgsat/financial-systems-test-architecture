"""Customer lifecycle tests: registration, profile retrieval, and updates."""

import pytest

from banking_quality.clients.customer_client import CustomerApiClient
from banking_quality.factories.customer_factory import CustomerDataFactory


@pytest.fixture
def customer_client() -> CustomerApiClient:
    return CustomerApiClient()


@pytest.mark.customer
@pytest.mark.smoke
def test_customer_registration_and_retrieval(customer_client: CustomerApiClient):
    """Verify that a freshly registered customer can be retrieved via the REST API."""
    payload = CustomerDataFactory.create_customer_payload(prefix="cst")
    customer_id = customer_client.register_customer_via_web(payload)
    assert customer_id > 0, "Registered customer ID must be a positive integer"

    # Retrieve customer profile independently via REST
    customer = customer_client.get_customer(customer_id)
    assert customer.id == customer_id
    assert customer.firstName == payload["firstName"]
    assert customer.lastName == payload["lastName"]
    assert customer.address.street == payload["street"]
    assert customer.address.city == payload["city"]
    assert customer.address.state == payload["state"]
    assert customer.address.zipCode == payload["zipCode"]
    assert customer.ssn == payload["ssn"]


@pytest.mark.customer
def test_customer_profile_update(customer_client: CustomerApiClient):
    """Verify updating customer profile details via POST /customers/update/{customerId}."""
    payload = CustomerDataFactory.create_customer_payload(prefix="upd")
    customer_id = customer_client.register_customer_via_web(payload)

    new_city = "UpdatedMetro"
    new_phone = "212-555-9999"

    resp = customer_client.update_customer(
        customer_id=customer_id,
        first_name=payload["firstName"],
        last_name=payload["lastName"],
        street=payload["street"],
        city=new_city,
        state=payload["state"],
        zip_code=payload["zipCode"],
        phone_number=new_phone,
        ssn=payload["ssn"],
        username=payload["username"],
        password=payload["password"],
        expected_status=200,
    )
    assert resp.status_code == 200

    # Independently verify the updated values
    updated_customer = customer_client.get_customer(customer_id)
    assert updated_customer.address.city == new_city
    assert updated_customer.phoneNumber == new_phone
