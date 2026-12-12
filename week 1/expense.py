if __package__:
    from .transaction import Transaction
else:
    from transaction import Transaction


class Expense(Transaction):
    def get_type(self) -> str:
        return "EXPENSE"

    def get_signed_amount(self) -> float:
        return -self.amount

    def display(self) -> str:
        return (
            f"Expense | {self.date} | {self.category} | "
            f"-Rs.{self.amount:.2f}"
        )