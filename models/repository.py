from database.db import get_connection

class FinanceRepository:
    def add_transaction(self, item):
        with get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO transactions(kind,amount,category,description,transaction_date)
                   VALUES(?,?,?,?,?)""",
                (item.kind, item.amount, item.category, item.description, item.transaction_date)
            )
            return cur.lastrowid

    def update_transaction(self, item):
        with get_connection() as conn:
            cur = conn.execute(
                """UPDATE transactions SET kind=?,amount=?,category=?,description=?,transaction_date=?
                   WHERE id=?""",
                (item.kind, item.amount, item.category, item.description, item.transaction_date, item.id)
            )
            if cur.rowcount == 0:
                raise ValueError("This transaction no longer exists.")

    def delete_transaction(self, transaction_id):
        with get_connection() as conn:
            cur = conn.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
            return cur.rowcount > 0

    def get_transaction(self, transaction_id):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM transactions WHERE id=?", (transaction_id,)).fetchone()
            return dict(row) if row else None

    def list_transactions(self, search="", category="All", kind="All", start_date="", end_date=""):
        sql = "SELECT * FROM transactions WHERE 1=1"
        params = []
        if search.strip():
            term = f"%{search.strip()}%"
            sql += " AND (description LIKE ? OR category LIKE ?)"
            params.extend([term, term])
        if category != "All":
            sql += " AND category=?"
            params.append(category)
        if kind != "All":
            sql += " AND kind=?"
            params.append(kind)
        if start_date:
            sql += " AND transaction_date>=?"
            params.append(start_date)
        if end_date:
            sql += " AND transaction_date<=?"
            params.append(end_date)
        sql += " ORDER BY transaction_date DESC, id DESC"
        with get_connection() as conn:
            return [dict(r) for r in conn.execute(sql, params).fetchall()]

    def summary(self, month=None):
        sql = "SELECT kind, COALESCE(SUM(amount),0) total FROM transactions"
        params = []
        if month:
            sql += " WHERE substr(transaction_date,1,7)=?"
            params.append(month)
        sql += " GROUP BY kind"
        result = {"Income": 0.0, "Expense": 0.0}
        with get_connection() as conn:
            for row in conn.execute(sql, params):
                result[row["kind"]] = float(row["total"])
        return result

    def category_expenses(self, month):
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT category, SUM(amount) total FROM transactions
                   WHERE kind='Expense' AND substr(transaction_date,1,7)=?
                   GROUP BY category ORDER BY total DESC""", (month,)
            ).fetchall()
            return [(r["category"], float(r["total"])) for r in rows]

    def save_budget(self, month, category, amount):
        with get_connection() as conn:
            conn.execute(
                """INSERT INTO budgets(month,category,limit_amount) VALUES(?,?,?)
                   ON CONFLICT(month,category) DO UPDATE SET limit_amount=excluded.limit_amount""",
                (month, category, amount)
            )

    def delete_budget(self, budget_id):
        with get_connection() as conn:
            cur = conn.execute("DELETE FROM budgets WHERE id=?", (budget_id,))
            return cur.rowcount > 0

    def list_budgets(self, month):
        with get_connection() as conn:
            return [dict(r) for r in conn.execute(
                "SELECT * FROM budgets WHERE month=? ORDER BY category", (month,)
            ).fetchall()]

    def get_setting(self, key, default=""):
        with get_connection() as conn:
            row = conn.execute("SELECT setting_value FROM settings WHERE setting_key=?", (key,)).fetchone()
            return row["setting_value"] if row else default

    def save_setting(self, key, value):
        with get_connection() as conn:
            conn.execute(
                """INSERT INTO settings(setting_key,setting_value) VALUES(?,?)
                   ON CONFLICT(setting_key) DO UPDATE SET setting_value=excluded.setting_value""",
                (key, value)
            )
