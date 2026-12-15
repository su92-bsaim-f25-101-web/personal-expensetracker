import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from analytics.charts import (
    expenses_by_category,
    generate_charts,
    income_expense_by_period,
    load_transactions,
    normalize_transactions,
    spending_by_period,
)


class AnalyticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.records = pd.DataFrame(
            [
                {
                    "type": "income",
                    "amount": 2000,
                    "category": "Salary",
                    "date": "2026-12-01",
                },
                {
                    "type": "EXPENSE",
                    "amount": 50,
                    "category": "Food",
                    "date": "2026-12-02",
                },
                {
                    "type": "EXPENSE",
                    "amount": 25,
                    "category": "Food",
                    "date": "2026-12-03",
                },
                {
                    "type": "EXPENSE",
                    "amount": 400,
                    "category": "Rent",
                    "date": "2027-01-02",
                },
                {
                    "type": "INCOME",
                    "amount": 1000,
                    "category": "Salary",
                    "date": "2027-01-02",
                },
            ]
        )

    def test_category_and_period_totals(self) -> None:
        transactions = normalize_transactions(self.records)
        category_totals = expenses_by_category(transactions).set_index("category")
        self.assertEqual(category_totals.loc["Food", "expenses"], 75)
        self.assertEqual(category_totals.loc["Rent", "expenses"], 400)

        weekly = spending_by_period(transactions, "weekly")
        self.assertEqual(weekly["expenses"].tolist(), [75, 0, 0, 0, 400])
        monthly = income_expense_by_period(transactions, "monthly")
        self.assertEqual(monthly["income"].tolist(), [2000, 1000])
        self.assertEqual(monthly["expenses"].tolist(), [75, 400])

    def test_loads_project_json_and_csv_formats(self) -> None:
        record_list = self.records.to_dict(orient="records")
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            json_path = directory / "transactions.json"
            csv_path = directory / "transactions.csv"
            json_path.write_text(json.dumps(record_list), encoding="utf-8")
            self.records.to_csv(csv_path, index=False)

            self.assertEqual(len(load_transactions(json_path)), len(record_list))
            self.assertEqual(len(load_transactions(csv_path)), len(record_list))

    def test_rejects_invalid_transaction_values(self) -> None:
        invalid_records = self.records.copy()
        invalid_records.loc[0, "amount"] = -1
        with self.assertRaisesRegex(ValueError, "positive finite number"):
            normalize_transactions(invalid_records)

        invalid_records = self.records.copy()
        invalid_records.loc[0, "date"] = "12/01/2026"
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            normalize_transactions(invalid_records)

    def test_periods_without_spending_are_kept_as_zero(self) -> None:
        transactions = normalize_transactions(
            pd.DataFrame(
                [
                    {
                        "type": "EXPENSE",
                        "amount": 50,
                        "category": "Food",
                        "date": "2026-12-02",
                    },
                    {
                        "type": "INCOME",
                        "amount": 1000,
                        "category": "Salary",
                        "date": "2027-01-05",
                    },
                    {
                        "type": "EXPENSE",
                        "amount": 25,
                        "category": "Food",
                        "date": "2027-02-04",
                    },
                ]
            )
        )
        monthly_spending = spending_by_period(transactions, "monthly")
        monthly_comparison = income_expense_by_period(transactions, "monthly")

        self.assertEqual(monthly_spending["expenses"].tolist(), [50, 0, 25])
        self.assertEqual(monthly_comparison["income"].tolist(), [0, 1000, 0])
        self.assertEqual(monthly_comparison["expenses"].tolist(), [50, 0, 25])

    def test_generates_all_four_charts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            chart_paths = generate_charts(self.records, temporary_directory)
            self.assertEqual(len(chart_paths), 4)
            for chart_path in chart_paths.values():
                self.assertTrue(chart_path.is_file())
                self.assertGreater(chart_path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
