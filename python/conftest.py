"""Root pytest configuration and shared fixtures for Banking Quality Engineering."""

from collections.abc import Generator

import pytest

from banking_quality.clients.base_client import BaseApiClient
from banking_quality.config import settings


@pytest.fixture(scope="session")
def env_settings():
    """Provides access to immutable environment settings."""
    return settings


@pytest.fixture(scope="session")
def api_client() -> Generator[BaseApiClient, None, None]:
    """Provides a shared API client session across tests."""
    client = BaseApiClient(base_url=settings.api_base_url, timeout=settings.request_timeout)
    yield client


@pytest.fixture(scope="session")
def demo_credentials():
    """Provides default fallback credentials for smoke testing."""
    return {"username": settings.demo_username, "password": settings.demo_password}
