"""Manage category names and filter Week 1 transactions."""

from transaction_records import TransactionRecord, get_category, get_transaction_type


def validate_category_name(name: str) -> str:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Category name must not be empty.")
    return name.strip()


class CategoryManager:
    def __init__(self) -> None:
        self._categories: dict[str, str] = {}

    def add_category(self, name: str) -> None:
        clean_name = validate_category_name(name)
        key = clean_name.casefold()
        if key in self._categories:
            raise ValueError(f"Category already exists: {clean_name}")
        self._categories[key] = clean_name

    def remove_category(self, name: str) -> None:
        clean_name = validate_category_name(name)
        key = clean_name.casefold()
        if key not in self._categories:
            raise ValueError(f"Category does not exist: {clean_name}")
        del self._categories[key]

    def get_categories(self) -> list[str]:
        return list(self._categories.values())

    def filter_transactions(
        self,
        transactions: list[TransactionRecord],
        category: str | None = None,
        transaction_type: str | None = None,
    ) -> list[TransactionRecord]:
        return filter_transactions(transactions, category, transaction_type)


def filter_transactions(
    transactions: list[TransactionRecord],
    category: str | None = None,
    transaction_type: str | None = None,
) -> list[TransactionRecord]:
    category_key = None
    if category is not None:
        category_key = validate_category_name(category).casefold()

    type_key = None
    if transaction_type is not None:
        if not isinstance(transaction_type, str):
            raise ValueError("Transaction type must be INCOME or EXPENSE.")
        type_key = transaction_type.upper()
        if type_key not in {"INCOME", "EXPENSE"}:
            raise ValueError("Transaction type must be INCOME or EXPENSE.")

    matches = []
    for transaction in transactions:
        if category_key is not None:
            if get_category(transaction).casefold() != category_key:
                continue
        if type_key is not None and get_transaction_type(transaction) != type_key:
            continue
        matches.append(transaction)
    return matches
