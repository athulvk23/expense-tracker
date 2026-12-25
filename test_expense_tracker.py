import tkinter as tk
from tkinter import filedialog, messagebox

import pytest

from expense_tracker import ExpenseTracker


@pytest.fixture(scope="module")
def root():
    window = tk.Tk()
    yield window
    window.destroy()


@pytest.fixture
def app(root, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # never touch the real expenses.csv
    for name in ("showinfo", "showwarning", "showerror"):
        monkeypatch.setattr(messagebox, name, lambda *a, **k: None)
    yield ExpenseTracker(root)
    for widget in root.winfo_children():
        widget.destroy()


def add(app, kind, amount, category, description="", date="2099-01-01"):
    app.type_var.set(kind)
    app.amount_var.set(amount)
    app.category_var.set(category)
    app.desc_var.set(description)
    app.date_var.set(date)
    app.add_expense()


def test_totals_and_saving(app):
    add(app, "Income", "50000", "Salary")
    add(app, "Expense", "1200", "Food", "ചായ ₹")
    add(app, "Expense", "not a number", "Food")
    assert "48,800.00" in app.balance_label["text"]
    app.tree.delete(*app.tree.get_children())
    app.load_expenses()
    assert [row[3] for row in app.expenses] == ["", "ചായ ₹"]


def test_can_edit_without_importing_first(app):
    assert app.tree.bind("<Double-1>")


def test_import_and_export(app, tmp_path, monkeypatch):
    (tmp_path / "s.csv").write_text(
        "Date,Description,Amount\n2026-12-02,Amazon order,999\n2026-12-03,Current electric bill,800\n"
        "2026-12-04,Parent transfer,50\n2026-12-05,House rent,9000\n")
    monkeypatch.setattr(filedialog, "askopenfilename", lambda **k: "s.csv")
    monkeypatch.setattr(filedialog, "asksaveasfilename", lambda **k: "out.xlsx")
    app.import_statement()
    assert [row[2] for row in app.expenses] == ["Shopping", "Utilities", "Other", "Rent"]
    app.export_data()
    assert (tmp_path / "out.xlsx").stat().st_size > 0
