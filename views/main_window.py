import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
import csv
import shutil
from pathlib import Path

from database.db import initialize_database, DB_PATH
from models.repository import FinanceRepository
from controllers.transaction_controller import TransactionController, CATEGORIES
from views.transaction_dialog import TransactionDialog

THEMES = {
    "Light": {"bg":"#f3f6fb","panel":"#ffffff","sidebar":"#17243a","text":"#182235",
              "muted":"#64748b","accent":"#2563eb","border":"#dce4ef","danger":"#c2413b"},
    "Dark": {"bg":"#111827","panel":"#1f2937","sidebar":"#0b1220","text":"#f3f4f6",
             "muted":"#aab4c4","accent":"#60a5fa","border":"#374151","danger":"#f87171"}
}

class FinanceApp(tk.Tk):
    def __init__(self):
        super().__init__()
        initialize_database()
        self.repo = FinanceRepository()
        self.controller = TransactionController(self.repo)
        self.currency = self.repo.get_setting("currency", "EUR")
        self.theme_name = self.repo.get_setting("theme", "Light")
        self.confirm_delete = self.repo.get_setting("confirm_delete", "Yes") == "Yes"
        self.palette = THEMES.get(self.theme_name, THEMES["Light"])
        self.title("NOVA FINANCE | Personal Expense & Budget Tracker")
        self.geometry("1180x760")
        self.minsize(900, 620)
        self.configure(bg=self.palette["bg"])
        self._configure_style()
        self._build_menu()
        self._build_shell()
        self.show_dashboard()
        self._bind_shortcuts()

    def _configure_style(self):
        p = self.palette
        s = ttk.Style(self)
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure(".", font=("Segoe UI", 10))
        s.configure("TFrame", background=p["bg"])
        s.configure("Panel.TFrame", background=p["panel"])
        s.configure("TLabel", background=p["bg"], foreground=p["text"])
        s.configure("Panel.TLabel", background=p["panel"], foreground=p["text"])
        s.configure("Muted.TLabel", background=p["bg"], foreground=p["muted"])
        s.configure("PageTitle.TLabel", font=("Segoe UI Semibold", 23), background=p["bg"], foreground=p["text"])
        s.configure("CardValue.TLabel", font=("Segoe UI Semibold", 19), background=p["panel"], foreground=p["text"])
        s.configure("CardCaption.TLabel", font=("Segoe UI", 9), background=p["panel"], foreground=p["muted"])
        s.configure("DialogTitle.TLabel", font=("Segoe UI Semibold", 16), foreground=p["text"])
        s.configure("Error.TLabel", foreground=p["danger"], font=("Segoe UI", 8))
        s.configure("TButton", padding=(12, 8))
        s.configure("Accent.TButton", background=p["accent"], foreground="#ffffff", padding=(14, 9), font=("Segoe UI Semibold", 9))
        s.map("Accent.TButton", background=[("active", p["accent"]), ("pressed", p["accent"])])
        s.configure("Treeview", rowheight=32, background=p["panel"], fieldbackground=p["panel"],
                    foreground=p["text"], bordercolor=p["border"], font=("Segoe UI", 9))
        s.configure("Treeview.Heading", background=p["bg"], foreground=p["text"], font=("Segoe UI Semibold", 9), padding=8)
        s.map("Treeview", background=[("selected", p["accent"])], foreground=[("selected", "#ffffff")])
        s.configure("TEntry", padding=7)
        s.configure("TCombobox", padding=6)

    def _build_menu(self):
        bar = tk.Menu(self)
        file_menu = tk.Menu(bar, tearoff=False)
        file_menu.add_command(label="New transaction    Ctrl+N", command=self.add_transaction)
        file_menu.add_command(label="Export transactions to CSV    Ctrl+E", command=self.export_csv)
        file_menu.add_command(label="Backup database", command=self.backup_database)
        file_menu.add_separator()
        file_menu.add_command(label="Exit    Ctrl+Q", command=self._on_exit)
        bar.add_cascade(label="File", menu=file_menu)
        nav = tk.Menu(bar, tearoff=False)
        for label, fn in [("Dashboard", self.show_dashboard), ("Transactions", self.show_transactions),
                          ("Reports & Budget", self.show_reports), ("Settings", self.show_settings)]:
            nav.add_command(label=label, command=fn)
        bar.add_cascade(label="Navigate", menu=nav)
        help_menu = tk.Menu(bar, tearoff=False)
        help_menu.add_command(label="Keyboard shortcuts", command=self.show_shortcuts)
        help_menu.add_command(label="About", command=lambda: messagebox.showinfo(
            "About NOVA Finance", "NOVA Finance\nPersonal Expense & Budget Tracker\nIEN4 — User Interface Programming"))
        bar.add_cascade(label="Help", menu=help_menu)
        self.config(menu=bar)

    def _build_shell(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.sidebar = tk.Frame(self, bg=self.palette["sidebar"], width=220)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)
        tk.Label(self.sidebar, text="NOVA", bg=self.palette["sidebar"], fg="#ffffff",
                 font=("Segoe UI Semibold", 23)).pack(anchor="w", padx=22, pady=(25, 0))
        tk.Label(self.sidebar, text="PERSONAL FINANCE", bg=self.palette["sidebar"], fg="#9fb0c9",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=24, pady=(0, 28))
        self.nav_buttons = []
        for label, fn in [("⌂   Overview", self.show_dashboard), ("▤   Transactions", self.show_transactions),
                          ("▥   Reports & Budget", self.show_reports), ("⚙   Settings", self.show_settings)]:
            b = tk.Button(self.sidebar, text=label, command=fn, anchor="w", relief="flat",
                          bd=0, padx=20, pady=13, bg=self.palette["sidebar"], fg="#dce6f5",
                          activebackground="#263954", activeforeground="#ffffff",
                          font=("Segoe UI", 10), cursor="hand2")
            b.pack(fill="x", padx=9, pady=2)
            self.nav_buttons.append(b)
        tk.Frame(self.sidebar, bg="#34445c", height=1).pack(fill="x", padx=20, pady=20)
        tk.Button(self.sidebar, text="+  Add transaction", command=self.add_transaction,
                  bg=self.palette["accent"], fg="#ffffff", activebackground=self.palette["accent"],
                  activeforeground="#ffffff", relief="flat", bd=0, pady=11,
                  font=("Segoe UI Semibold", 9), cursor="hand2").pack(fill="x", padx=17)
        tk.Label(self.sidebar, text="Local database • Private by default", bg=self.palette["sidebar"],
                 fg="#91a2ba", font=("Segoe UI", 8), wraplength=175).pack(side="bottom", pady=18, padx=15)
        self.main = ttk.Frame(self, padding=(26, 22))
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=1)

    def _bind_shortcuts(self):
        self.bind_all("<Control-n>", lambda _e: self.add_transaction())
        self.bind_all("<Control-f>", lambda _e: self._focus_search())
        self.bind_all("<Control-e>", lambda _e: self.export_csv())
        self.bind_all("<F5>", lambda _e: self.refresh_current())
        self.bind_all("<Control-q>", lambda _e: self._on_exit())

    def _focus_search(self):
        if hasattr(self, "search_entry") and self.search_entry.winfo_exists():
            self.search_entry.focus_set()

    def _clear(self):
        for w in self.main.winfo_children():
            w.destroy()
        self.search_entry = None

    def _header(self, title, subtitle):
        top = ttk.Frame(self.main)
        top.grid(row=0, column=0, sticky="ew")
        ttk.Label(top, text=title, style="PageTitle.TLabel").pack(anchor="w")
        ttk.Label(top, text=subtitle, style="Muted.TLabel").pack(anchor="w", pady=(4, 0))

    def _money(self, amount):
        return f"{self.currency} {amount:,.2f}"

    def _card(self, parent, title, value, note, col):
        card = ttk.Frame(parent, style="Panel.TFrame", padding=18)
        card.grid(row=0, column=col, sticky="ew", padx=6, pady=5)
        ttk.Label(card, text=title, style="CardCaption.TLabel").pack(anchor="w")
        ttk.Label(card, text=value, style="CardValue.TLabel").pack(anchor="w", pady=(9, 4))
        ttk.Label(card, text=note, style="CardCaption.TLabel").pack(anchor="w")
        return card

    def _make_tree(self, parent, rows, height=10):
        frame = ttk.Frame(parent)
        cols = ("id", "date", "kind", "category", "description", "amount")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=height, selectmode="browse")
        headings = {"id":"ID", "date":"DATE", "kind":"TYPE", "category":"CATEGORY",
                    "description":"DESCRIPTION", "amount":f"AMOUNT ({self.currency})"}
        widths = {"id":55, "date":110, "kind":95, "category":125, "description":260, "amount":145}
        for c in cols:
            tree.heading(c, text=headings[c])
            tree.column(c, width=widths[c], anchor="w")
        for r in rows:
            tree.insert("", "end", values=(r["id"], r["transaction_date"], r["kind"], r["category"],
                                           r["description"], f'{r["amount"]:,.2f}'))
        y = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        x = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)
        tree.grid(row=0, column=0, sticky="nsew")
        y.grid(row=0, column=1, sticky="ns")
        x.grid(row=1, column=0, sticky="ew")
        frame.tree = tree
        return frame

    def show_dashboard(self):
        self.current_page = "dashboard"
        self._clear()
        self._header("Good to see you", "Here is your personal finance overview.")
        body = ttk.Frame(self.main)
        body.grid(row=1, column=0, sticky="nsew", pady=(22, 0))
        for col in range(3):
            body.grid_columnconfigure(col, weight=1)
        month = date.today().strftime("%Y-%m")
        s = self.repo.summary(month)
        balance = s["Income"] - s["Expense"]
        self._card(body, "MONTHLY INCOME", self._money(s["Income"]), "Money received this month", 0)
        self._card(body, "MONTHLY EXPENSES", self._money(s["Expense"]), "Money spent this month", 1)
        self._card(body, "AVAILABLE BALANCE", self._money(balance), "Income minus expenses", 2)
        ttk.Label(body, text="Recent activity", font=("Segoe UI Semibold", 14)).grid(
            row=1, column=0, columnspan=3, sticky="w", pady=(28, 12))
        recent = self._make_tree(body, self.repo.list_transactions()[:8], height=8)
        recent.grid(row=2, column=0, columnspan=3, sticky="nsew")
        body.grid_rowconfigure(2, weight=1)
        ttk.Button(body, text="View all transactions  →", command=self.show_transactions).grid(
            row=3, column=0, sticky="w", pady=14)

    def show_transactions(self):
        self.current_page = "transactions"
        self._clear()
        self._header("Transactions", "Keep every income and expense in one organized place.")
        body = ttk.Frame(self.main)
        body.grid(row=1, column=0, sticky="nsew", pady=(20, 0))
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(1, weight=1)
        filters = ttk.Frame(body)
        filters.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.search_var = tk.StringVar()
        self.category_var = tk.StringVar(value="All")
        self.kind_var = tk.StringVar(value="All")
        self.start_var = tk.StringVar()
        self.end_var = tk.StringVar()
        ttk.Label(filters, text="Search").pack(side="left")
        self.search_entry = ttk.Entry(filters, textvariable=self.search_var, width=18)
        self.search_entry.pack(side="left", padx=(6, 12))
        ttk.Label(filters, text="Category").pack(side="left")
        ttk.Combobox(filters, textvariable=self.category_var, values=["All"] + CATEGORIES,
                     width=13, state="readonly").pack(side="left", padx=6)
        ttk.Label(filters, text="Type").pack(side="left")
        ttk.Combobox(filters, textvariable=self.kind_var, values=["All", "Income", "Expense"],
                     width=10, state="readonly").pack(side="left", padx=6)
        ttk.Label(filters, text="From").pack(side="left")
        ttk.Entry(filters, textvariable=self.start_var, width=11).pack(side="left", padx=5)
        ttk.Label(filters, text="To").pack(side="left")
        ttk.Entry(filters, textvariable=self.end_var, width=11).pack(side="left", padx=5)
        ttk.Button(filters, text="Apply", style="Accent.TButton", command=self.apply_filters).pack(side="left", padx=5)
        ttk.Button(filters, text="Reset", command=self.reset_filters).pack(side="left")
        self.table_frame = self._make_tree(body, self.repo.list_transactions(), height=13)
        self.table_frame.grid(row=1, column=0, sticky="nsew")
        self.tree = self.table_frame.tree
        actions = ttk.Frame(body)
        actions.grid(row=2, column=0, sticky="ew", pady=12)
        ttk.Button(actions, text="+ Add transaction", style="Accent.TButton", command=self.add_transaction).pack(side="left")
        ttk.Button(actions, text="Edit selected", command=self.edit_selected).pack(side="left", padx=8)
        ttk.Button(actions, text="Delete selected", command=self.delete_selected).pack(side="left")
        ttk.Button(actions, text="Export CSV", command=self.export_csv).pack(side="right")

    def apply_filters(self):
        start, end = self.start_var.get().strip(), self.end_var.get().strip()
        for value, label in [(start, "From date"), (end, "To date")]:
            if value:
                try: datetime.strptime(value, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Invalid date", f"{label} must use YYYY-MM-DD.")
                    return
        if start and end and start > end:
            messagebox.showerror("Invalid date range", "The From date must not be later than the To date.")
            return
        rows = self.repo.list_transactions(self.search_var.get(), self.category_var.get(),
                    self.kind_var.get(), start, end)
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert("", "end", values=(r["id"], r["transaction_date"], r["kind"],
                r["category"], r["description"], f'{r["amount"]:,.2f}'))

    def reset_filters(self):
        self.search_var.set(""); self.category_var.set("All"); self.kind_var.set("All")
        self.start_var.set(""); self.end_var.set("")
        self.apply_filters()

    def _selected_id(self):
        if not hasattr(self, "tree") or not self.tree.winfo_exists():
            return None
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Select a transaction from the table first.")
            return None
        return int(self.tree.item(selected[0], "values")[0])

    def add_transaction(self):
        TransactionDialog(self, self.controller, self.currency, theme=self.palette, on_saved=self.refresh_current)

    def edit_selected(self):
        tid = self._selected_id()
        if tid is not None:
            record = self.repo.get_transaction(tid)
            if not record:
                messagebox.showerror("Record not found", "This transaction may have been removed. Refresh and try again.")
                self.refresh_current()
                return
            TransactionDialog(self, self.controller, self.currency, record=record,
                              theme=self.palette, on_saved=self.refresh_current)

    def delete_selected(self):
        tid = self._selected_id()
        if tid is None: return
        if self.confirm_delete and not messagebox.askyesno(
                "Confirm deletion", "Delete this transaction permanently?"):
            return
        self.repo.delete_transaction(tid)
        self.refresh_current()
        messagebox.showinfo("Deleted", "The transaction was deleted.")

    def show_reports(self):
        self.current_page = "reports"
        self._clear()
        self._header("Reports & budgets", "Understand category spending and keep monthly limits on track.")
        body = ttk.Frame(self.main)
        body.grid(row=1, column=0, sticky="nsew", pady=(18, 0))
        body.grid_columnconfigure(0, weight=1)
        month_var = tk.StringVar(value=date.today().strftime("%Y-%m"))
        top = ttk.Frame(body)
        top.grid(row=0, column=0, sticky="ew")
        ttk.Label(top, text="Report month (YYYY-MM)").pack(side="left")
        ttk.Entry(top, textvariable=month_var, width=12).pack(side="left", padx=8)
        ttk.Button(top, text="Refresh report", style="Accent.TButton", command=lambda: load_report()).pack(side="left")
        summary_frame = ttk.Frame(body)
        summary_frame.grid(row=1, column=0, sticky="ew", pady=14)
        chart_frame = ttk.Frame(body)
        chart_frame.grid(row=2, column=0, sticky="nsew")
        budget_frame = ttk.Frame(body)
        budget_frame.grid(row=3, column=0, sticky="ew", pady=(14, 0))

        def load_report():
            month = month_var.get().strip()
            try: datetime.strptime(month, "%Y-%m")
            except ValueError:
                messagebox.showerror("Invalid month", "Enter month as YYYY-MM, e.g. 2026-12.")
                return
            for w in summary_frame.winfo_children() + chart_frame.winfo_children() + budget_frame.winfo_children():
                w.destroy()
            s = self.repo.summary(month)
            for col in range(3):
                summary_frame.grid_columnconfigure(col, weight=1)
            for i, (label, value) in enumerate([("Income", s["Income"]), ("Expenses", s["Expense"]),
                                                 ("Net balance", s["Income"]-s["Expense"])]):
                card = ttk.Frame(summary_frame, style="Panel.TFrame", padding=12)
                card.grid(row=0, column=i, sticky="ew", padx=5)
                ttk.Label(card, text=label, style="CardCaption.TLabel").pack(anchor="w")
                ttk.Label(card, text=self._money(value), style="CardValue.TLabel").pack(anchor="w", pady=5)
            ttk.Label(chart_frame, text="Expenses by category", font=("Segoe UI Semibold", 13)).pack(anchor="w", pady=(8, 5))
            data = self.repo.category_expenses(month)
            if not data:
                ttk.Label(chart_frame, text="No expense records for this month yet.", style="Muted.TLabel").pack(anchor="w")
            else:
                max_value = max(v for _, v in data) or 1
                canvas = tk.Canvas(chart_frame, height=min(250, 45*len(data)+20), bg=self.palette["bg"], highlightthickness=0)
                canvas.pack(fill="x")
                for i, (cat, val) in enumerate(data):
                    y = 12 + i*42
                    canvas.create_text(4, y+10, text=cat, anchor="w", fill=self.palette["text"], font=("Segoe UI", 9))
                    x0, x1 = 130, 130 + int(450 * val/max_value)
                    canvas.create_rectangle(x0, y, x1, y+22, fill=self.palette["accent"], outline="")
                    canvas.create_text(x1+8, y+11, text=self._money(val), anchor="w", fill=self.palette["text"], font=("Segoe UI", 9))
            ttk.Label(budget_frame, text="Monthly category budgets", font=("Segoe UI Semibold", 13)).grid(row=0, column=0, sticky="w", pady=(5, 8))
            budget_tree = ttk.Treeview(budget_frame, columns=("category","limit","spent","status"), show="headings", height=4)
            for c, label, width in [("category","Category",160),("limit","Budget limit",140),("spent","Spent",140),("status","Status",160)]:
                budget_tree.heading(c, text=label); budget_tree.column(c, width=width, anchor="w")
            budget_tree.grid(row=1, column=0, sticky="ew")
            expenses = dict(data)
            for b in self.repo.list_budgets(month):
                spent = expenses.get(b["category"], 0)
                status = "Over budget" if spent > b["limit_amount"] else "Within budget"
                budget_tree.insert("", "end", values=(b["category"], self._money(b["limit_amount"]), self._money(spent), status))
            form = ttk.Frame(budget_frame)
            form.grid(row=2, column=0, sticky="w", pady=8)
            cat_var, amount_var = tk.StringVar(value="Food"), tk.StringVar()
            ttk.Label(form, text="Category").pack(side="left")
            ttk.Combobox(form, textvariable=cat_var, values=CATEGORIES, state="readonly", width=15).pack(side="left", padx=5)
            ttk.Label(form, text="Limit").pack(side="left")
            ttk.Entry(form, textvariable=amount_var, width=12).pack(side="left", padx=5)
            def save_budget():
                try:
                    amount = float(amount_var.get().replace(",", "."))
                    if amount <= 0: raise ValueError
                    self.repo.save_budget(month, cat_var.get(), amount)
                    load_report()
                    messagebox.showinfo("Budget saved", "Budget created or updated successfully.")
                except ValueError:
                    messagebox.showerror("Invalid amount", "Budget must be a positive number.")
            ttk.Button(form, text="Save / update budget", command=save_budget).pack(side="left", padx=5)
            def delete_budget():
                selected = budget_tree.selection()
                if not selected:
                    messagebox.showwarning("Select budget", "Select a budget row first.")
                    return
                category = budget_tree.item(selected[0], "values")[0]
                matches = [b for b in self.repo.list_budgets(month) if b["category"] == category]
                if matches and messagebox.askyesno("Delete budget", f"Delete the {category} budget?"):
                    self.repo.delete_budget(matches[0]["id"])
                    load_report()
            ttk.Button(form, text="Delete selected budget", command=delete_budget).pack(side="left", padx=5)
        load_report()

    def show_settings(self):
        self.current_page = "settings"
        self._clear()
        self._header("Settings", "Personalize the application experience.")
        body = ttk.Frame(self.main, padding=18)
        body.grid(row=1, column=0, sticky="nw", pady=20)
        currency_var = tk.StringVar(value=self.currency)
        theme_var = tk.StringVar(value=self.theme_name)
        confirm_var = tk.BooleanVar(value=self.confirm_delete)
        ttk.Label(body, text="Display currency").grid(row=0, column=0, sticky="w", pady=10)
        ttk.Combobox(body, textvariable=currency_var, values=["EUR","USD","GBP","BDT"],
                     state="readonly", width=20).grid(row=0, column=1, padx=18)
        ttk.Label(body, text="Appearance").grid(row=1, column=0, sticky="w", pady=10)
        theme_options = ttk.Frame(body)
        theme_options.grid(row=1, column=1, sticky="w", padx=18)
        ttk.Radiobutton(theme_options, text="Light", value="Light", variable=theme_var).pack(side="left", padx=(0, 12))
        ttk.Radiobutton(theme_options, text="Dark", value="Dark", variable=theme_var).pack(side="left")
        ttk.Label(body, text="Delete protection").grid(row=2, column=0, sticky="w", pady=10)
        ttk.Checkbutton(body, text="Ask before deleting a transaction", variable=confirm_var).grid(
            row=2, column=1, sticky="w", padx=18)
        ttk.Label(body, text="Database location").grid(row=3, column=0, sticky="w", pady=10)
        ttk.Label(body, text=str(DB_PATH), style="Muted.TLabel").grid(row=3, column=1, sticky="w", padx=18)
        def save():
            self.repo.save_setting("currency", currency_var.get())
            self.repo.save_setting("theme", theme_var.get())
            self.repo.save_setting("confirm_delete", "Yes" if confirm_var.get() else "No")
            self.currency, self.theme_name = currency_var.get(), theme_var.get()
            self.confirm_delete = confirm_var.get()
            messagebox.showinfo("Settings saved", "Preferences saved. The interface will refresh.")
            self.palette = THEMES[self.theme_name]
            self._configure_style()
            self.configure(bg=self.palette["bg"])
            self._build_shell_refresh()
        ttk.Button(body, text="Save preferences", style="Accent.TButton", command=save).grid(
            row=3, column=1, sticky="e", pady=18)

    def _build_shell_refresh(self):
        # Rebuild widgets so selected theme is applied consistently.
        for w in self.winfo_children():
            w.destroy()
        self._configure_style()
        self._build_menu()
        self._build_shell()
        self.show_settings()

    def export_csv(self):
        rows = self.repo.list_transactions()
        if not rows:
            messagebox.showinfo("Nothing to export", "There are no transactions to export yet.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
            filetypes=[("CSV files","*.csv")], initialfile="finance-transactions.csv")
        if not path: return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=["id","kind","amount","category","description","transaction_date"])
                writer.writeheader()
                writer.writerows(rows)
            messagebox.showinfo("Export complete", f"Transactions exported to:\n{path}")
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc))

    def backup_database(self):
        path = filedialog.asksaveasfilename(defaultextension=".db",
            filetypes=[("SQLite database","*.db")], initialfile="finance-backup.db")
        if not path: return
        try:
            shutil.copy2(DB_PATH, path)
            messagebox.showinfo("Backup complete", f"Database backup saved to:\n{path}")
        except OSError as exc:
            messagebox.showerror("Backup failed", str(exc))

    def show_shortcuts(self):
        messagebox.showinfo("Keyboard shortcuts",
            "Ctrl+N  Add transaction\nCtrl+F  Focus transaction search\nCtrl+E  Export CSV\nF5  Refresh current view\nCtrl+Q  Exit")

    def refresh_current(self):
        page = getattr(self, "current_page", "dashboard")
        {"dashboard": self.show_dashboard, "transactions": self.show_transactions,
         "reports": self.show_reports, "settings": self.show_settings}.get(page, self.show_dashboard)()

    def _on_exit(self):
        if messagebox.askyesno("Exit application", "Are you sure you want to close NOVA Finance?"):
            self.destroy()
