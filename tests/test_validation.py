import unittest
from controllers.transaction_controller import validate_transaction

class ValidationTests(unittest.TestCase):
    def values(self):
        return dict(kind="Expense", amount_text="12.50", category="Food",
                    description="Lunch", date_text="2026-12-03")

    def test_valid_record(self):
        errors, amount = validate_transaction(**self.values())
        self.assertEqual(errors, {})
        self.assertEqual(amount, 12.5)

    def test_zero_amount_rejected(self):
        v = self.values(); v["amount_text"] = "0"
        self.assertIn("amount", validate_transaction(**v)[0])

    def test_invalid_date_rejected(self):
        v = self.values(); v["date_text"] = "03/12/2026"
        self.assertIn("date_text", validate_transaction(**v)[0])

    def test_blank_description_rejected(self):
        v = self.values(); v["description"] = " "
        self.assertIn("description", validate_transaction(**v)[0])

    def test_invalid_type_rejected(self):
        v = self.values(); v["kind"] = "Transfer"
        self.assertIn("kind", validate_transaction(**v)[0])

if __name__ == "__main__":
    unittest.main()
