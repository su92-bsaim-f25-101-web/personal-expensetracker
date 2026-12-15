"""Run a small report and search example with Week 1's saved records."""

import json
from pathlib import Path

from transaction_records import TransactionRecord, get_amount, get_category, get_date
from .reports import monthly_breakdown
from .search import search_transactions, sort_transactions


def main() -> None:
    records_path = (
        Path(__file__).resolve().parent.parent
        / "week-1"
        / "transactions_week1.json"
    )
    with records_path.open("r", encoding="utf-8") as file:
        transactions: list[TransactionRecord] = json.load(file)

    print("Monthly reports:")
    for report in monthly_breakdown(transactions):
        print(
            f"{report.year}-{report.month:02d}: "
            f"income Rs.{report.total_income:.2f}, "
            f"expenses Rs.{report.total_expenses:.2f}, "
            f"net Rs.{report.net_balance:.2f}, "
            f"top category {report.top_expense_category or 'none'}"
        )

    grocery_transactions = search_transactions(
        transactions,
        category="Groceries",
        transaction_type="EXPENSE",
    )
    print("Groceries expenses, largest first:")
    for transaction in sort_transactions(
        grocery_transactions, by="amount", descending=True
    ):
        print(
            f"{get_date(transaction)} | {get_category(transaction)} | "
            f"Rs.{get_amount(transaction):.2f}"
        )


if __name__ == "__main__":
    main()
