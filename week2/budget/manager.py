"""Set category spending limits and check them against transactions."""

import math
from dataclasses import dataclass

from transaction_records import (
    TransactionRecord,
    get_amount,
    get_category,
    get_transaction_type,
)


@dataclass(frozen=True)
class BudgetStatus:
    category: str
    limit: float
    spent: float
    remaining: float
    status: str

    @property
    def message(self) -> str:
        if self.status == "EXCEEDED":
            return f"Alert: {self.category} budget exceeded."
        if self.status == "REACHED":
            return f"Alert: {self.category} budget reached."
        if self.status == "WARNING":
            return f"Warning: {self.category} budget is nearly used."
        return f"{self.category} budget is within its limit."


class BudgetManager:
    def __init__(self, warning_threshold: float = 0.8) -> None:
        if (
            isinstance(warning_threshold, bool)
            or not isinstance(warning_threshold, (int, float))
            or not math.isfinite(warning_threshold)
            or not 0 < warning_threshold <= 1
        ):
            raise ValueError("Warning threshold must be greater than 0 and at most 1.")

        self.warning_threshold = float(warning_threshold)
        self._limits: dict[str, tuple[str, float]] = {}

    def set_limit(self, category: str, amount: float) -> None:
        clean_category = self._validate_category(category)
        if (
            isinstance(amount, bool)
            or not isinstance(amount, (int, float))
            or not math.isfinite(amount)
            or amount <= 0
        ):
            raise ValueError("Budget limit must be a positive number.")

        self._limits[clean_category.casefold()] = (clean_category, float(amount))

    def check_budgets(
        self, transactions: list[TransactionRecord]
    ) -> list[BudgetStatus]:
        spending: dict[str, float] = {}
        for transaction in transactions:
            if get_transaction_type(transaction) == "EXPENSE":
                key = get_category(transaction).casefold()
                spending[key] = spending.get(key, 0.0) + get_amount(transaction)

        results = []
        for key, (category, limit) in self._limits.items():
            spent = spending.get(key, 0.0)
            if spent > limit:
                status = "EXCEEDED"
            elif spent == limit:
                status = "REACHED"
            elif spent >= limit * self.warning_threshold:
                status = "WARNING"
            else:
                status = "OK"

            results.append(
                BudgetStatus(
                    category=category,
                    limit=limit,
                    spent=spent,
                    remaining=limit - spent,
                    status=status,
                )
            )
        return results

    @staticmethod
    def _validate_category(category: str) -> str:
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Category name must not be empty.")
        return category.strip()
