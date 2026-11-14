"""Base HTTP client abstraction for ParaBank REST API."""

from typing import Any

import requests
from requests import Response, Session

from banking_quality.config import settings
from banking_quality.utilities.logger import get_logger

logger = get_logger("BaseApiClient")


class ApiError(Exception):
    """Exception raised when an API request fails unexpectedly."""

    def __init__(self, message: str, status_code: int | None = None, response_text: str = ""):
        super().__init__(message)
        self.status_code = status_code
        self.response_text = response_text


class RateLimitError(ApiError):
    """Exception raised when Cloudflare WAF or server returns HTTP 429 Rate Limited."""

    def __init__(
        self,
        message: str,
        status_code: int = 429,
        response_text: str = "",
        retry_after: int | None = None,
    ):
        super().__init__(message, status_code=status_code, response_text=response_text)
        self.retry_after = retry_after


class BaseApiClient:
    """Base client managing HTTP communication, logging, and error handling."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
        session: Session | None = None,
    ):
        self.base_url = (base_url or settings.api_base_url).rstrip("/")
        self.timeout = timeout or settings.request_timeout
        self.session = session or requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/json, text/plain, */*",
                "User-Agent": "Banking-Quality-Engineering-Client/1.0",
            }
        )

    def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        data: Any | None = None,
        json_data: Any | None = None,
        headers: dict[str, str] | None = None,
        expected_status: int | None = None,
    ) -> Response:
        """Execute an HTTP request with logging and diagnostic capture."""
        full_path = path if path.startswith("http") else f"{self.base_url}/{path.lstrip('/')}"
        req_headers = headers or {}

        logger.debug(f"HTTP {method} -> {full_path} | params: {params} | json: {json_data}")

        try:
            response = self.session.request(
                method=method,
                url=full_path,
                params=params,
                data=data,
                json=json_data,
                headers=req_headers,
                timeout=self.timeout,
            )
        except requests.exceptions.RequestException as exc:
            logger.error(f"HTTP Request failed to {full_path}: {exc}")
            raise ApiError(f"Connection failure to {full_path}: {exc}") from exc

        logger.debug(
            f"HTTP {response.status_code} <- {full_path} | length: {len(response.content)}"
        )

        if response.status_code == 429:
            retry_after_str = response.headers.get("Retry-After")
            retry_after = (
                int(retry_after_str) if retry_after_str and retry_after_str.isdigit() else None
            )
            msg = (
                f"Rate limited (HTTP 429) on {method} {full_path}. "
                f"Retry-After: {retry_after}s. Detail: {response.text[:300]}"
            )
            logger.warning(msg)
            raise RateLimitError(msg, response_text=response.text, retry_after=retry_after)

        if expected_status and response.status_code != expected_status:
            msg = (
                f"Unexpected status code {response.status_code} (expected {expected_status}) "
                f"for {method} {full_path}: {response.text[:500]}"
            )
            logger.warning(msg)
            raise ApiError(msg, status_code=response.status_code, response_text=response.text)

        return response

    def get(self, path: str, **kwargs: Any) -> Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> Response:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> Response:
        return self.request("DELETE", path, **kwargs)
