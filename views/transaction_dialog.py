import tkinter as tk
from tkinter import ttk
from datetime import date
from controllers.transaction_controller import CATEGORIES, validate_transaction

class TransactionDialog(tk.Toplevel):
    def __init__(self, parent, controller, currency, record=None, theme=None, on_saved=None):
        super().__init__(parent)
        self.controller, self.record, self.currency = controller, record, currency
        self.theme = theme or {}
        self.on_saved = on_saved
        self.title("Edit transaction" if record else "New transaction")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.configure(bg=self.theme.get("bg", "#f4f6fb"))

        self.vars = {
            "kind": tk.StringVar(value=(record or {}).get("kind", "Expense")),
            "amount_text": tk.StringVar(value=str((record or {}).get("amount", ""))),
            "category": tk.StringVar(value=(record or {}).get("category", "Food")),
            "description": tk.StringVar(value=(record or {}).get("description", "")),
            "date_text": tk.StringVar(value=(record or {}).get("transaction_date", date.today().isoformat()))
        }
        self.error_labels = {}
        outer = ttk.Frame(self, padding=22)
        outer.grid(sticky="nsew")
        outer.columnconfigure(1, weight=1)
        ttk.Label(outer, text="Transaction details", style="DialogTitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 15))

        fields = [
            ("kind", "Transaction type", ttk.Combobox(outer, textvariable=self.vars["kind"],
                values=["Income", "Expense"], state="readonly")),
            ("amount_text", f"Amount ({currency})", ttk.Entry(outer, textvariable=self.vars["amount_text"])),
            ("category", "Category", ttk.Combobox(outer, textvariable=self.vars["category"],
                values=CATEGORIES, state="readonly")),
            ("description", "Description", ttk.Entry(outer, textvariable=self.vars["description"])),
            ("date_text", "Date (YYYY-MM-DD)", ttk.Entry(outer, textvariable=self.vars["date_text"]))
        ]
        for row, (key, label, widget) in enumerate(fields, start=1):
            ttk.Label(outer, text=label).grid(row=row*2-1, column=0, sticky="w", padx=(0, 16), pady=(7, 2))
            widget.grid(row=row*2-1, column=1, sticky="ew", pady=(7, 2), ipady=4)
            err = ttk.Label(outer, text="", style="Error.TLabel")
            err.grid(row=row*2, column=1, sticky="w")
            self.error_labels[key] = err

        buttons = ttk.Frame(outer)
        buttons.grid(row=12, column=0, columnspan=2, sticky="e", pady=(18, 0))
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(buttons, text="Save transaction", style="Accent.TButton", command=self.save).pack(side="right")
        self.bind("<Return>", lambda _e: self.save())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.update_idletasks()
        self.geometry(f"+{parent.winfo_rootx()+70}+{parent.winfo_rooty()+45}")

    def save(self):
        values = {k: v.get() for k, v in self.vars.items()}
        errors, _ = validate_transaction(**values)
        for key, label in self.error_labels.items():
            label.configure(text=errors.get(key, ""))
        if errors:
            return
        try:
            if self.record:
                self.controller.update(self.record["id"], values)
            else:
                self.controller.create(values)
        except Exception as exc:
            self.error_labels["amount_text"].configure(text=f"Could not save: {exc}")
            return
        if self.on_saved:
            self.on_saved()
        self.destroy()
