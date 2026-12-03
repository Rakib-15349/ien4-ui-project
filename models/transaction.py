from dataclasses import dataclass

@dataclass
class Transaction:
    id: int | None
    kind: str
    amount: float
    category: str
    description: str
    transaction_date: str
