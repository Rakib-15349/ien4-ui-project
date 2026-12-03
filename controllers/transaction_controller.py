from datetime import datetime
from models.transaction import Transaction

CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Health", "Education",
              "Entertainment", "Housing", "Salary", "Freelance", "Other"]

def validate_transaction(kind, amount_text, category, description, date_text):
    errors = {}
    if kind not in ("Income", "Expense"):
        errors["kind"] = "Select Income or Expense."
    try:
        amount = float(str(amount_text).replace(",", ".").strip())
        if amount <= 0:
            errors["amount"] = "Amount must be greater than zero."
    except (ValueError, TypeError):
        amount = 0.0
        errors["amount"] = "Enter a valid amount, e.g. 25.50."
    if not category or not category.strip():
        errors["category"] = "Please select a category."
    if not description or not description.strip():
        errors["description"] = "Description is required."
    elif len(description.strip()) > 100:
        errors["description"] = "Use 100 characters or fewer."
    try:
        datetime.strptime(date_text.strip(), "%Y-%m-%d")
    except (ValueError, AttributeError):
        errors["date_text"] = "Use YYYY-MM-DD (for example 2026-12-03)."
    return errors, amount

class TransactionController:
    def __init__(self, repository):
        self.repository = repository

    def create(self, values):
        errors, amount = validate_transaction(**values)
        if errors:
            return errors
        item = Transaction(None, values["kind"], amount, values["category"].strip(),
                           values["description"].strip(), values["date_text"].strip())
        self.repository.add_transaction(item)
        return {}

    def update(self, transaction_id, values):
        errors, amount = validate_transaction(**values)
        if errors:
            return errors
        item = Transaction(transaction_id, values["kind"], amount, values["category"].strip(),
                           values["description"].strip(), values["date_text"].strip())
        self.repository.update_transaction(item)
        return {}
