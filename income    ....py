from transaction import Transaction


class Income(Transaction):
    def get_type(self) -> str:
        return "INCOME"

    def get_signed_amount(self) -> float:
        return self.amount

    def display(self) -> str:
        return (
            f"Income  | {self.date} | {self.category} | "
            f"+Rs.{self.amount:.2f}"
        )