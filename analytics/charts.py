"""Load transaction records and generate expense analytics charts."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Literal, Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

Period = Literal["weekly", "monthly"]
REQUIRED_COLUMNS = {"type", "amount", "category", "date"}
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "week-1" / "transactions_week1.json"


def normalize_transactions(records: pd.DataFrame) -> pd.DataFrame:
    """Validate transaction columns and return normalized Pandas records."""
    missing_columns = REQUIRED_COLUMNS.difference(records.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Transaction data is missing required columns: {missing}")
    if records.empty:
        raise ValueError("Transaction data contains no records.")

    frame = records.loc[:, ["type", "amount", "category", "date"]].copy()
    frame["type"] = frame["type"].astype("string").str.strip().str.upper()
    invalid_type = frame["type"].isna() | ~frame["type"].isin(
        {"INCOME", "EXPENSE"}
    )
    if invalid_type.any():
        raise ValueError("Each transaction type must be INCOME or EXPENSE.")

    frame["category"] = frame["category"].astype("string").str.strip()
    invalid_category = frame["category"].isna() | frame["category"].eq("")
    if invalid_category.any():
        raise ValueError("Each transaction must have a non-empty category.")

    amounts = pd.to_numeric(frame["amount"], errors="coerce")
    finite_amounts = amounts.map(
        lambda value: math.isfinite(value) if pd.notna(value) else False
    )
    if (amounts.isna() | ~finite_amounts | amounts.le(0)).any():
        raise ValueError("Each transaction amount must be a positive finite number.")
    frame["amount"] = amounts.astype(float)

    date_values = frame["date"].astype("string").str.strip()
    dates = pd.to_datetime(date_values, format="%Y-%m-%d", errors="coerce")
    if dates.isna().any():
        raise ValueError("Each transaction date must use YYYY-MM-DD format.")
    frame["date"] = dates
    return frame


def load_transactions(path: str | Path) -> pd.DataFrame:
    """Load the project's JSON transaction list or a CSV with matching columns."""
    input_path = Path(path)
    if not input_path.is_file():
        raise FileNotFoundError(f"Transaction data file not found: {input_path}")

    suffix = input_path.suffix.lower()
    if suffix == ".json":
        with input_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list) or any(
            not isinstance(record, dict) for record in data
        ):
            raise ValueError("JSON transaction data must be a list of objects.")
        records = pd.DataFrame.from_records(data)
    elif suffix == ".csv":
        records = pd.read_csv(input_path)
    else:
        raise ValueError("Transaction data must be a .json or .csv file.")

    return normalize_transactions(records)


def expenses_by_category(transactions: pd.DataFrame) -> pd.DataFrame:
    """Return expense totals grouped by category."""
    frame = normalize_transactions(transactions)
    expenses = frame.loc[frame["type"] == "EXPENSE"]
    return (
        expenses.groupby("category", as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "expenses"})
    )


def _period_start(dates: pd.Series, period: Period) -> pd.Series:
    if period == "weekly":
        return dates.dt.to_period("W-SUN").dt.start_time
    if period == "monthly":
        return dates.dt.to_period("M").dt.to_timestamp()
    raise ValueError("Period must be 'weekly' or 'monthly'.")


def _period_range(transactions: pd.DataFrame, period: Period) -> pd.DatetimeIndex:
    starts = _period_start(transactions["date"], period)
    frequency = "W-MON" if period == "weekly" else "MS"
    return pd.date_range(starts.min(), starts.max(), freq=frequency)


def spending_by_period(
    transactions: pd.DataFrame, period: Period
) -> pd.DataFrame:
    """Return expense totals by Monday-based week or calendar month."""
    if period not in {"weekly", "monthly"}:
        raise ValueError("Period must be 'weekly' or 'monthly'.")
    frame = normalize_transactions(transactions)
    periods = _period_range(frame, period)
    expenses = frame.loc[frame["type"] == "EXPENSE"].copy()
    expenses["period"] = _period_start(expenses["date"], period)
    totals = expenses.groupby("period")["amount"].sum()
    return (
        totals.reindex(periods, fill_value=0)
        .rename("expenses")
        .rename_axis("period")
        .reset_index()
    )


def income_expense_by_period(
    transactions: pd.DataFrame, period: Period
) -> pd.DataFrame:
    """Return income and expense totals by Monday-based week or calendar month."""
    frame = normalize_transactions(transactions)
    frame["period"] = _period_start(frame["date"], period)
    totals = frame.pivot_table(
        index="period",
        columns="type",
        values="amount",
        aggfunc="sum",
        fill_value=0,
    )
    totals = totals.reindex(
        index=_period_range(frame, period),
        columns=["INCOME", "EXPENSE"],
        fill_value=0,
    )
    totals.columns = ["income", "expenses"]
    return totals.rename_axis("period").reset_index()


def _currency_axis(axis: plt.Axes) -> None:
    axis.yaxis.set_major_formatter(
        FuncFormatter(lambda value, _: f"Rs. {value:,.0f}")
    )


def _save_figure(figure: plt.Figure, path: Path) -> None:
    try:
        figure.savefig(path, dpi=160, bbox_inches="tight")
    finally:
        plt.close(figure)


def _plot_category_expenses(
    transactions: pd.DataFrame, output_path: Path
) -> None:
    totals = expenses_by_category(transactions).sort_values("expenses")
    height = max(4.5, min(10.0, len(totals) * 0.45))
    figure, axis = plt.subplots(figsize=(10, height))
    axis.set_title("Expenses by Category")
    axis.set_xlabel("Total expenses (Rs.)")
    if totals.empty:
        axis.text(
            0.5,
            0.5,
            "No expense records",
            ha="center",
            va="center",
            transform=axis.transAxes,
        )
        axis.set_axis_off()
    else:
        bars = axis.barh(totals["category"], totals["expenses"], color="#4472C4")
        axis.bar_label(
            bars,
            labels=[f"Rs. {value:,.2f}" for value in totals["expenses"]],
            padding=4,
        )
        axis.grid(axis="x", linestyle="--", alpha=0.35)
        axis.set_axisbelow(True)
    figure.tight_layout()
    _save_figure(figure, output_path)


def _plot_spending_trend(
    transactions: pd.DataFrame, period: Period, output_path: Path
) -> None:
    totals = spending_by_period(transactions, period)
    figure, axis = plt.subplots(figsize=(10, 5.5))
    axis.set_title(f"{period.title()} Spending Trend")
    axis.set_xlabel("Week starting" if period == "weekly" else "Month")
    axis.set_ylabel("Expenses (Rs.)")
    if totals.empty:
        axis.text(
            0.5,
            0.5,
            "No expense records",
            ha="center",
            va="center",
            transform=axis.transAxes,
        )
    else:
        positions = list(range(len(totals)))
        labels = [
            date.strftime("%Y-%m-%d" if period == "weekly" else "%Y-%m")
            for date in totals["period"]
        ]
        axis.plot(
            positions,
            totals["expenses"],
            marker="o",
            linewidth=2,
            color="#ED7D31",
        )
        axis.set_xticks(positions, labels)
        axis.tick_params(axis="x", rotation=30)
        axis.set_ylim(bottom=0)
        axis.grid(axis="y", linestyle="--", alpha=0.35)
        _currency_axis(axis)
    figure.tight_layout()
    _save_figure(figure, output_path)


def _plot_income_vs_expenses(
    transactions: pd.DataFrame, output_path: Path
) -> None:
    totals = income_expense_by_period(transactions, "monthly")
    figure, axis = plt.subplots(figsize=(10, 5.5))
    positions = list(range(len(totals)))
    width = 0.38
    axis.bar(
        [position - width / 2 for position in positions],
        totals["income"],
        width,
        label="Income",
        color="#70AD47",
    )
    axis.bar(
        [position + width / 2 for position in positions],
        totals["expenses"],
        width,
        label="Expenses",
        color="#C00000",
    )
    axis.set_title("Monthly Income vs Expenses")
    axis.set_xlabel("Month")
    axis.set_ylabel("Amount (Rs.)")
    axis.set_xticks(
        positions,
        [date.strftime("%Y-%m") for date in totals["period"]],
        rotation=30,
    )
    axis.legend()
    axis.grid(axis="y", linestyle="--", alpha=0.35)
    axis.set_axisbelow(True)
    _currency_axis(axis)
    figure.tight_layout()
    _save_figure(figure, output_path)


def generate_charts(
    transactions: pd.DataFrame, output_dir: str | Path
) -> dict[str, Path]:
    """Create category, weekly, monthly, and income-versus-expense PNG charts."""
    frame = normalize_transactions(transactions)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    chart_paths = {
        "category_expenses": destination / "category_expenses.png",
        "weekly_spending": destination / "weekly_spending.png",
        "monthly_spending": destination / "monthly_spending.png",
        "income_vs_expenses": destination / "income_vs_expenses.png",
    }
    _plot_category_expenses(frame, chart_paths["category_expenses"])
    _plot_spending_trend(frame, "weekly", chart_paths["weekly_spending"])
    _plot_spending_trend(frame, "monthly", chart_paths["monthly_spending"])
    _plot_income_vs_expenses(frame, chart_paths["income_vs_expenses"])
    return chart_paths


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Generate category, weekly, monthly, and income-versus-expense charts "
            "from JSON or CSV transaction records."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help=f"JSON or CSV transaction file (default: {DEFAULT_INPUT})",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "charts",
        help="directory for generated PNG files (default: project/charts)",
    )
    args = parser.parse_args(argv)

    transactions = load_transactions(args.input)
    chart_paths = generate_charts(transactions, args.output_dir)
    for chart_path in chart_paths.values():
        print(f"Created {chart_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
