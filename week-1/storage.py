import json
from pathlib import Path

if __package__:
    from .expense import Expense
    from .income import Income
    from .transaction import Transaction
else:
    from expense import Expense
    from income import Income
    from transaction import Transaction


class StorageManager:
    def __init__(self, file_path: str | Path | None = None) -> None:
        self.file_path = Path(file_path) if file_path else Path(__file__).with_name(
            "transactions_week1.json"
        )

    def save_transactions(self, transactions: list[Transaction]) -> None:
        data = [transaction.to_dict() for transaction in transactions]
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

    def load_transactions(self) -> list[Transaction]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        transaction_types = {"EXPENSE": Expense, "INCOME": Income}
        transactions = []
        for item in data:
            transaction_class = transaction_types.get(item.get("type"))
            if transaction_class is None:
                raise ValueError(f"Unknown transaction type: {item.get('type')}")
            transactions.append(
                transaction_class(
                    amount=item["amount"],
                    category=item["category"],
                    date=item["date"],
                )
            )
        return transactions