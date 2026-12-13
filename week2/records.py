"""Backward-compatible imports for the shared transaction helpers."""

from transaction_records import (
    TransactionObject,
    TransactionRecord,
    get_amount,
    get_category,
    get_transaction_type,
)

__all__ = [
    "TransactionObject",
    "TransactionRecord",
    "get_amount",
    "get_category",
    "get_transaction_type",
]
