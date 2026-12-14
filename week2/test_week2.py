"""Focused tests for Week 2 budget and category features."""

import unittest

from .budget import BudgetManager
from .categories import CategoryManager, filter_transactions


class WeekTwoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.transactions = [
            {"type": "EXPENSE", "amount": 80.0, "category": "Groceries"},
            {"type": "EXPENSE", "amount": 20.0, "category": "groceries"},
            {"type": "INCOME", "amount": 500.0, "category": "Salary"},
        ]

    def test_budget_counts_expenses_and_reports_remaining_amount(self) -> None:
        budgets = BudgetManager()
        budgets.set_limit("Groceries", 125.0)

        result = budgets.check_budgets(self.transactions)[0]

        self.assertEqual(result.status, "WARNING")
        self.assertEqual(result.spent, 100.0)
        self.assertEqual(result.remaining, 25.0)

    def test_budget_distinguishes_reached_from_exceeded(self) -> None:
        budgets = BudgetManager()
        budgets.set_limit("Groceries", 100.0)

        result = budgets.check_budgets(self.transactions)[0]
        self.assertEqual(result.status, "REACHED")

        over_limit = self.transactions + [
            {"type": "EXPENSE", "amount": 1.0, "category": "Groceries"}
        ]
        result = budgets.check_budgets(over_limit)[0]
        self.assertEqual(result.status, "EXCEEDED")
        self.assertEqual(result.remaining, -1.0)

    def test_categories_validate_and_prevent_case_insensitive_duplicates(self) -> None:
        categories = CategoryManager()
        categories.add_category("  Groceries  ")

        with self.assertRaises(ValueError):
            categories.add_category("groceries")
        with self.assertRaises(ValueError):
            categories.add_category(" ")

        self.assertEqual(categories.get_categories(), ["Groceries"])

    def test_filter_matches_category_and_type_without_case_sensitivity(self) -> None:
        results = filter_transactions(
            self.transactions,
            category=" groceries ",
            transaction_type="expense",
        )

        self.assertEqual(len(results), 2)


if __name__ == "__main__":
    unittest.main()
