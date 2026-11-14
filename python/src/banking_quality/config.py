"""Configuration loader for Banking Quality Engineering Framework."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Search for .env in current directory, parent, and repo root
current_dir = Path(__file__).resolve().parent
repo_root = current_dir.parents[2]
env_path = repo_root / ".env"

if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Immutable environment settings."""

    base_url: str = os.getenv("BASE_URL", "https://parabank.parasoft.com/parabank")
    api_base_url: str = os.getenv(
        "API_BASE_URL", "https://parabank.parasoft.com/parabank/services/bank"
    )
    test_env: str = os.getenv("TEST_ENV", "demo")  # demo | local | controlled
    request_timeout: float = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "15.0"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    demo_username: str = os.getenv("DEMO_USERNAME", "john")
    demo_password: str = os.getenv("DEMO_PASSWORD", "demo")
    ci: bool = os.getenv("CI", "false").lower() in ("true", "1", "yes")


settings = Settings()
