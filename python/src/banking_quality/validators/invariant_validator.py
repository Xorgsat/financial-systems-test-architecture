"""Financial transaction invariant validator using decimal-safe arithmetic."""

from decimal import Decimal, ROUND_HALF_EVEN
from typing import Dict, Any


class InvariantViolationError(AssertionError):
    """Raised when a financial invariant is violated."""

    def __init__(self, message: str, diagnostics: Dict[str, Any]):
        super().__init__(message)
        self.diagnostics = diagnostics


class FinancialInvariantValidator:
    """Enforces mathematical invariants on financial state transitions."""

    TWO_PLACES = Decimal("0.01")

    @classmethod
    def quantize(cls, val: Decimal) -> Decimal:
        return val.quantize(cls.TWO_PLACES, rounding=ROUND_HALF_EVEN)

    @classmethod
    def validate_transfer_invariants(
        cls,
        source_id: int,
        source_before: Decimal,
        source_after: Decimal,
        destination_id: int,
        destination_before: Decimal,
        destination_after: Decimal,
        amount: Decimal,
    ) -> None:
        """Validate conservation of value and dual-account debit/credit invariants.

        Invariants:
        1. S_after == S_before - amount
        2. D_after == D_before + amount
        3. S_after + D_after == S_before + D_before (Conservation of combined value)
        """
        s_before = cls.quantize(source_before)
        s_after = cls.quantize(source_after)
        d_before = cls.quantize(destination_before)
        d_after = cls.quantize(destination_after)
        amt = cls.quantize(amount)

        expected_source_after = s_before - amt
        expected_dest_after = d_before + amt
        total_before = s_before + d_before
        total_after = s_after + d_after

        diagnostics = {
            "sourceAccount": {
                "id": source_id,
                "balanceBefore": str(s_before),
                "balanceAfter": str(s_after),
                "expected": str(expected_source_after),
            },
            "destinationAccount": {
                "id": destination_id,
                "balanceBefore": str(d_before),
                "balanceAfter": str(d_after),
                "expected": str(expected_dest_after),
            },
            "amount": str(amt),
            "totalBefore": str(total_before),
            "totalAfter": str(total_after),
            "deltaSum": str(total_after - total_before),
        }

        if s_after != expected_source_after:
            raise InvariantViolationError(
                f"Source account {source_id} debit invariant violated! "
                f"Expected {expected_source_after}, observed {s_after}",
                diagnostics,
            )

        if d_after != expected_dest_after:
            raise InvariantViolationError(
                f"Destination account {destination_id} credit invariant violated! "
                f"Expected {expected_dest_after}, observed {d_after}",
                diagnostics,
            )

        if total_after != total_before:
            raise InvariantViolationError(
                f"Conservation of value violated! Total before was {total_before}, "
                f"total after is {total_after}. Delta: {total_after - total_before}",
                diagnostics,
            )

    @classmethod
    def validate_billpay_invariants(
        cls,
        account_id: int,
        balance_before: Decimal,
        balance_after: Decimal,
        amount: Decimal,
    ) -> None:
        """Validate single-account debit invariant for external disbursements."""
        b_before = cls.quantize(balance_before)
        b_after = cls.quantize(balance_after)
        amt = cls.quantize(amount)

        expected = b_before - amt
        if b_after != expected:
            diagnostics = {
                "accountId": account_id,
                "balanceBefore": str(b_before),
                "balanceAfter": str(b_after),
                "amount": str(amt),
                "expectedAfter": str(expected),
            }
            raise InvariantViolationError(
                f"Bill payment debit invariant violated on account {account_id}! "
                f"Expected {expected}, observed {b_after}",
                diagnostics,
            )
