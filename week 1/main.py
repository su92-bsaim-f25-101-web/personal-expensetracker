from expense import Expense
from income import Income
from storage import StorageManager
from transaction import InvalidTransactionError


def main() -> None:
    transactions = [
        Income(2500.00, "Salary", "2026-12-01"),
        Expense(85.50, "Groceries", "2026-12-02"),
    ]

    storage = StorageManager()
    storage.save_transactions(transactions)
    loaded_transactions = storage.load_transactions()

    print("Loaded transactions:")
    for transaction in loaded_transactions:
        print(transaction.display())

    balance = sum(
        transaction.get_signed_amount() for transaction in loaded_transactions
    )
    print(f"Net balance: Rs.{balance:.2f}")

    try:
        Expense(0, "Invalid example", "2026-12-03")
    except InvalidTransactionError as error:
        print(f"Caught InvalidTransactionError: {error}")


if __name__ == "__main__":
    main()