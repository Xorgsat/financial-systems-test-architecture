"""Structured logging with sensitive data masking for banking operations."""

import logging
import re
import sys
from typing import Any
from banking_quality.config import settings

SENSITIVE_PATTERNS = [
    (re.compile(r'("password"\s*:\s*")[^"]+(")', re.IGNORECASE), r'\1[REDACTED]\2'),
    (re.compile(r'("ssn"\s*:\s*")[^"]+(")', re.IGNORECASE), r'\1[REDACTED_SSN]\2'),
    (re.compile(r'(password=)[^&]+', re.IGNORECASE), r'\1[REDACTED]'),
    (re.compile(r'(login/[^/]+/)([^/]+)', re.IGNORECASE), r'\1[REDACTED]'),
]


def mask_sensitive_data(text: str) -> str:
    """Mask sensitive credentials and identifiers in log messages."""
    masked = text
    for pattern, replacement in SENSITIVE_PATTERNS:
        masked = pattern.sub(replacement, masked)
    return masked


class MaskingFormatter(logging.Formatter):
    """Custom log formatter that strips credentials and PII."""

    def format(self, record: logging.LogRecord) -> str:
        original = super().format(record)
        return mask_sensitive_data(original)


def get_logger(name: str) -> logging.Logger:
    """Obtain a structured logger with formatting and masking."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            MaskingFormatter("[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s")
        )
        logger.addHandler(handler)
        log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
        logger.setLevel(log_level)
        logger.propagate = False
    return logger
