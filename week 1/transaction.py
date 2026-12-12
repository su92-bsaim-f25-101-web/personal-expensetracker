from abc import ABC, abstractmethod
from datetime import datetime
import math


class InvalidTransactionError(Exception):
    """Raised when a transaction contains invalid data."""


class Transaction(ABC):
    def __init__(self, amount: float, category: str, date: str) -> None:
        self.amount = amount
        self.category = category
        self.date = date

    @property
    def amount(self) -> float:
        return self._amount

    @amount.setter
    def amount(self, value: float) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InvalidTransactionError("Amount must be a positive number.")
        if not math.isfinite(value) or value <= 0:
            raise InvalidTransactionError("Amount must be a positive number.")
        self._amount = float(value)

    @property
    def category(self) -> str:
        return self._category

    @category.setter
    def category(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise InvalidTransactionError("Category must not be empty.")
        self._category = value.strip()

    @property
    def date(self) -> str:
        return self._date

    @date.setter
    def date(self, value: str) -> None:
        try:
            parsed_date = datetime.strptime(value, "%Y-%m-%d")
        except (TypeError, ValueError) as error:
            raise InvalidTransactionError(
                "Date must be a valid date in YYYY-MM-DD format."
            ) from error
        if parsed_date.strftime("%Y-%m-%d") != value:
            raise InvalidTransactionError(
                "Date must be a valid date in YYYY-MM-DD format."
            )
        self._date = value

    @abstractmethod
    def get_type(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def get_signed_amount(self) -> float:
        raise NotImplementedError

    @abstractmethod
    def display(self) -> str:
        raise NotImplementedError

    def to_dict(self) -> dict[str, str | float]:
        return {
            "type": self.get_type(),
            "amount": self.amount,
            "category": self.category,
            "date": self.date,
        }