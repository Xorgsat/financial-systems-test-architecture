"""Base HTTP client abstraction for ParaBank REST API."""

from typing import Any, Dict, Optional
import requests
from requests import Response, Session

from banking_quality.config import settings
from banking_quality.utilities.logger import get_logger

logger = get_logger("BaseApiClient")


class ApiError(Exception):
    """Exception raised when an API request fails unexpectedly."""

    def __init__(self, message: str, status_code: Optional[int] = None, response_text: str = ""):
        super().__init__(message)
        self.status_code = status_code
        self.response_text = response_text


class BaseApiClient:
    """Base client managing HTTP communication, logging, and error handling."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        session: Optional[Session] = None,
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
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Any] = None,
        json_data: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
        expected_status: Optional[int] = None,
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
