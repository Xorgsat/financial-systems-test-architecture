"""Customer test data factory for isolated and deterministic test executions."""

import time
import random
from typing import Dict, Any


class CustomerDataFactory:
    """Generates randomized, valid customer payloads within ParaBank's VARCHAR(20) username constraint."""

    @staticmethod
    def create_customer_payload(prefix: str = "py") -> Dict[str, Any]:
        timestamp_short = str(int(time.time()))[-6:]
        random_suffix = random.randint(100, 999)
        # py (2) + _ + 6 + _ + 3 = 13 characters (well under 20 chars)
        username = f"{prefix[:3]}_{timestamp_short}_{random_suffix}"

        return {
            "firstName": "FinTech",
            "lastName": "Tester",
            "street": "100 Financial Way",
            "city": "Capital City",
            "state": "NY",
            "zipCode": "10001",
            "phoneNumber": "212-555-0144",
            "ssn": f"999-{random.randint(10, 99)}-{random.randint(1000, 9999)}",
            "username": username,
            "password": "SecurePassword123!",
        }
