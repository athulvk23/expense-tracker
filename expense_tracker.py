import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
import re

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("860x860")
        
        self.expenses = []
        self.file_name = "expenses.csv"
        # Initialize the UI before loading expenses to ensure all UI elements exist
        self.setup_ui()
        # Load expenses after UI is set up
        self.load_expenses()

    def setup_ui(self):
        # Professional total summary frame - Create this first so it's available for updates
        summary_frame = tk.Frame(self.root, bd=2, relief=tk.GROOVE, padx=8, pady=6, bg="#f8f8f8")
        summary_frame.grid(row=9, column=0, columnspan=4, pady=10, sticky="ew")
        self.total_label = tk.Label(summary_frame, text="", anchor="w", justify="left", font=("Segoe UI", 10, "bold"), bg="#f8f8f8")
        self.total_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.investment_label = tk.Label(summary_frame, text="", anchor="w", justify="left", font=("Segoe UI", 10, "bold"), fg="#1a5fff", bg="#f8f8f8")
        self.investment_label.pack(side=tk.LEFT, padx=(12,0))
        self.money_left_label = tk.Label(summary_frame, text="", anchor="e", justify="right", font=("Segoe UI", 10, "bold"), fg="#1a7f37", bg="#f8f8f8")
        self.money_left_label.pack(side=tk.RIGHT)
        self.balance_label = tk.Label(summary_frame, text="", anchor="e", justify="right", font=("Segoe UI", 10, "bold"), fg="#d97706", bg="#f8f8f8")
        self.balance_label.pack(side=tk.RIGHT, padx=(0, 10))

        # Entry fields
        self.type_var = tk.StringVar(value="Expense")
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar()
        self.desc_var = tk.StringVar()
        self.date_var = tk.StringVar()
        self.recurring_var = tk.BooleanVar()
        self.recurring_freq_var = tk.StringVar(value="Month")

        tk.Label(self.root, text="Type:").grid(row=0, column=0, padx=10, pady=10)
        ttk.Combobox(self.root, textvariable=self.type_var, values=["Expense", "Income", "Investment", "Saving"], state="readonly").grid(row=0, column=1, padx=10, pady=10)

        # Professional Preset Section
        preset_frame = tk.LabelFrame(self.root, text="Quick Presets", padx=8, pady=8, font=("Segoe UI", 10, "bold"))
        preset_frame.grid(row=0, column=2, rowspan=6, padx=12, pady=10, sticky="n")
        presets = [
            ("Expense", "Food"), ("Expense", "Transport"), ("Expense", "Rent"), ("Expense", "Utilities"),
            ("Expense", "Shopping"), ("Expense", "Medical"), ("Income", "Salary"), ("Income", "Bonus"),
            ("Investment", "Stocks"), ("Investment", "Mutual Fund"), ("Saving", "Bank"), ("Saving", "Later fun"),
            ("Saving", "Emergency Fund"), ("Saving", "Travel")
        ]
        def set_preset(t, c):
            self.type_var.set(t)
            self.category_var.set(c)
        for idx, (t, c) in enumerate(presets):
            btn = tk.Button(preset_frame, text=f"{t}: {c}", width=16, relief=tk.GROOVE, bg="#f0f0f0", fg="#222", font=("Segoe UI", 9))
            btn.grid(row=idx//2, column=idx%2, padx=2, pady=2, sticky="ew")
            btn.config(command=lambda t=t, c=c: set_preset(t, c))

        # Amount presets
        tk.Label(preset_frame, text="Amount Presets:", font=("Segoe UI", 9, "bold"), pady=6).grid(row=(len(presets)+1)//2, column=0, columnspan=2, sticky="w")
        amount_presets = [50,100, 200, 500, 1000, 2000, 5000,10000,]
        def set_amount(val):
            self.amount_var.set(str(val))
        for i, amt in enumerate(amount_presets):
            btn = tk.Button(preset_frame, text=f"₹{amt}", width=7, relief=tk.RIDGE, bg="#e0e0e0", fg="#222", font=("Segoe UI", 9))
            btn.grid(row=(len(presets)+2+i)//2, column=i%2, padx=2, pady=1, sticky="ew")
            btn.config(command=lambda val=amt: set_amount(val))

        tk.Label(self.root, text="Amount (₹):").grid(row=1, column=0, padx=10, pady=10)
        tk.Entry(self.root, textvariable=self.amount_var).grid(row=1, column=1, padx=10, pady=10)

        tk.Label(self.root, text="Category:").grid(row=2, column=0, padx=10, pady=10)
        tk.Entry(self.root, textvariable=self.category_var).grid(row=2, column=1, padx=10, pady=10)

        tk.Label(self.root, text="Description:").grid(row=3, column=0, padx=10, pady=10)
        tk.Entry(self.root, textvariable=self.desc_var).grid(row=3, column=1, padx=10, pady=10)

        tk.Label(self.root, text="Date (YYYY-MM-DD):").grid(row=4, column=0, padx=10, pady=10)
        tk.Entry(self.root, textvariable=self.date_var).grid(row=4, column=1, padx=10, pady=10)
        from datetime import datetime
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))

        tk.Checkbutton(self.root, text="Recurring", variable=self.recurring_var).grid(row=5, column=0, pady=5, sticky="w")
        tk.Label(self.root, text="Frequency:").grid(row=5, column=1, sticky="e", padx=(10,0))
        ttk.Combobox(self.root, textvariable=self.recurring_freq_var, values=["Day", "Week", "Month"], state="readonly", width=7).grid(row=5, column=2, padx=(0,0), pady=5, sticky="w")

        tk.Button(self.root, text="Add Entry", command=self.add_expense).grid(row=6, column=0, columnspan=2, pady=10)

        # Treeview for displaying entries
        columns = ("Type", "Amount", "Category", "Description", "Date", "Recurring", "Frequency")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", selectmode="extended")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.grid(row=7, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")

        # Scrollbar
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=7, column=4, sticky='ns')

        # Button row (separate from Add Entry)
        button_frame = tk.Frame(self.root)
        button_frame.grid(row=8, column=0, columnspan=4, pady=10)
        tk.Button(button_frame, text="Delete Selected", command=self.delete_expense, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Show Summary", command=self.show_summary, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Show Charts", command=self.show_charts, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Import Statement", command=self.import_statement, width=17, bg="#e8f5e9").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Export Data", command=self.export_data, width=15, bg="#e0f7fa").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Clear All Data", command=self.clear_all_data, width=15).pack(side=tk.LEFT, padx=5)
        # Grid weight configuration
        self.root.grid_rowconfigure(7, weight=1)
        self.root.grid_columnconfigure(2, weight=1)

        # Bind double-click and Return key for editing
        self.tree.bind("<Double-1>", self.edit_expense)
        self.tree.bind("<Return>", self.edit_expense)
        
        # Enable multiple selection with keyboard
        self.tree.bind("<Control-a>", lambda e: self.tree.selection_set(self.tree.get_children()))

    def import_statement(self):
        import pandas as pd
        from tkinter.filedialog import askopenfilename
        file_path = askopenfilename(
            title="Import Bank Statement",
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx *.xls")]
        )
        if not file_path:
            return
        try:
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path)
        except Exception as e:
            messagebox.showerror("Import Error", f"Could not read file: {e}")
            return
        col_map = {"amount": None, "date": None, "desc": None}
        for col in df.columns:
            lcol = col.lower()
            if "amount" in lcol:
                col_map["amount"] = col
            elif "date" in lcol:
                col_map["date"] = col
            elif "desc" in lcol or "narration" in lcol or "details" in lcol:
                col_map["desc"] = col
        if not all(col_map.values()):
            messagebox.showerror("Import Error", "Could not auto-detect columns. Please ensure your file has 'Amount', 'Date', and 'Description' columns.")
            return
        def auto_category(desc):
            # Match the start of a word, so "parent" and "current" are not rent
            desc = " " + re.sub(r"[^a-z0-9]+", " ", str(desc).lower())
            if any(" " + w in desc for w in ["salary", "credit", "deposit"]):
                return "Income", "Salary"
            if any(" " + w in desc for w in ["sip", "mutual", "fund"]):
                return "Investment", "Mutual Fund"
            if any(" " + w in desc for w in ["stock", "share", "equity"]):
                return "Investment", "Stocks"
            if any(" " + w in desc for w in ["gold"]):
                return "Investment", "Gold"
            if any(" " + w in desc for w in ["rent"]):
                return "Expense", "Rent"
            if any(" " + w in desc for w in ["food", "restaurant", "cafe"]):
                return "Expense", "Food"
            if any(" " + w in desc for w in ["fuel", "petrol", "diesel"]):
                return "Expense", "Transport"
            if any(" " + w in desc for w in ["electric", "water", "bill"]):
                return "Expense", "Utilities"
            if any(" " + w in desc for w in ["shopping", "amazon", "flipkart"]):
                return "Expense", "Shopping"
            if any(" " + w in desc for w in ["medical", "hospital", "pharmacy"]):
                return "Expense", "Medical"
            if any(" " + w in desc for w in ["saving", "sb account"]):
                return "Saving", "Bank"
            return "Expense", "Other"
        imported = 0
        for _, row in df.iterrows():
            amount = row[col_map["amount"]]
            date = row[col_map["date"]]
            desc = row[col_map["desc"]]
            try:
                amount = float(amount)
            except:
                continue
            type_, category = auto_category(desc)
            try:
                from datetime import datetime
                date = str(pd.to_datetime(date).date())
            except:
                date = str(date)
            if any(
                str(e[1]) == str(amount) and e[2] == category and e[3] == str(desc) and e[4] == date
                for e in self.expenses
            ):
                continue
            self.expenses.append([type_, amount, category, desc, date, "No", ""])
            self.tree.insert('', 'end', values=(type_, amount, category, desc, date, "No", ""))
            imported += 1
        self.save_expenses()
        self.update_total()
        messagebox.showinfo("Import Complete", f"Imported {imported} new transactions.")

    def add_expense(self):
        from datetime import datetime
        type_ = self.type_var.get()
        amount = self.amount_var.get()
        category = self.category_var.get()
        desc = self.desc_var.get()
        date = self.date_var.get()
        recurring = "Yes" if self.recurring_var.get() else "No"
        freq = self.recurring_freq_var.get() if self.recurring_var.get() else ""
        if not amount or not category or not date:
            messagebox.showwarning("Input Error", "Amount, Category, and Date are required.")
            return
        try:
            amount = float(amount)
        except ValueError:
            messagebox.showwarning("Input Error", "Amount must be a number.")
            return
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Input Error", "Date must be in YYYY-MM-DD format.")
            return
        self.expenses.append([type_, amount, category, desc, date, recurring, freq])
        self.tree.insert('', 'end', values=(type_, amount, category, desc, date, recurring, freq))
        self.save_expenses()
        self.update_total()
        self.type_var.set("Expense")
        self.amount_var.set("")
        self.category_var.set("")
        self.desc_var.set("")
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.recurring_var.set(False)
        self.recurring_freq_var.set("Month")

    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "No entry selected.")
            return
        for item in selected:
            values = self.tree.item(item, 'values')
            self.expenses = [exp for exp in self.expenses if tuple(map(str, exp)) != values]
            self.tree.delete(item)
        self.save_expenses()
        self.update_total()

    def show_summary(self):
        from collections import defaultdict
        monthly = {"Expense": defaultdict(float), "Income": defaultdict(float), "Investment": defaultdict(float), "Saving": defaultdict(float)}
        category = {"Expense": defaultdict(float), "Income": defaultdict(float), "Investment": defaultdict(float), "Saving": defaultdict(float)}
        recurring = {"Expense": 0.0, "Income": 0.0, "Investment": 0.0, "Saving": 0.0}
        for exp in self.expenses:
            # Unpack all 7 fields, ignore the 4th (desc) and 7th (freq) for summary
            if len(exp) == 7:
                type_, amount, cat, _, date, rec, _ = exp
            elif len(exp) == 6:
                type_, amount, cat, _, date, rec = exp
            else:
                continue
            try:
                amount = float(amount)
            except:
                continue
            month = date[:7]
            if type_ in monthly:
                monthly[type_][month] += amount
                category[type_][cat] += amount
                if rec == "Yes":
                    recurring[type_] += amount
        summary = ""
        sep = "="*44
        summary += f"{'EXPENSE TRACKER SUMMARY':^44}\n{sep}\n"
        for t in ("Expense", "Income", "Investment", "Saving"):
            summary += f"{t.upper()} SUMMARY\n{'-'*44}\n"
            summary += f"Monthly {t}s:\n"
            if monthly[t]:
                summary += f"{'Month':<10}{'Total (₹)':>15}\n"
                for m, total in sorted(monthly[t].items()):
                    summary += f"{m:<10}{total:>15.2f}\n"
                summary += f"{'Total':<10}{sum(monthly[t].values()):>15.2f}\n"
            else:
                summary += "No data.\n"
            summary += "\nBy Category:\n"
            if category[t]:
                summary += f"{'Category':<15}{'Total (₹)':>15}\n"
                for c, total in sorted(category[t].items()):
                    summary += f"{c:<15}{total:>15.2f}\n"
                summary += f"{'Total':<15}{sum(category[t].values()):>15.2f}\n"
            else:
                summary += "No data.\n"
            summary += f"\nRecurring {t}s: ₹{recurring[t]:.2f}\n"
            summary += f"{'-'*44}\n"
        summary += sep
        # Calculate summary values
        total_expense = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Expense")
        total_income = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Income")
        total_investment = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Investment")
        total_saving = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Saving")
        balance_money = total_income - total_expense - total_investment - total_saving
        summary += f"\n{'Saved Money:':<20} ₹{total_saving:,.2f}\n"
        summary += f"{'Balance Money:':<20} ₹{balance_money:,.2f}\n"
        summary += sep
        messagebox.showinfo("Summary", summary)

    def show_charts(self):
        import matplotlib.pyplot as plt
        from collections import defaultdict
        # Custom modal for chart type selection with presets
        chart_types = ["Expense", "Income", "Investment", "Saving"]
        chart_win = tk.Toplevel(self.root)
        chart_win.title("Select Chart Type")
        chart_win.geometry("320x180")
        chart_win.grab_set()
        tk.Label(chart_win, text="Select Chart Type", font=("Segoe UI", 12, "bold")).pack(pady=10)
        btn_frame = tk.Frame(chart_win)
        btn_frame.pack(pady=10)
        selected_type = tk.StringVar(value="")
        def select_and_show(t):
            selected_type.set(t)
            chart_win.destroy()
        for i, t in enumerate(chart_types):
            btn = tk.Button(btn_frame, text=t, width=12, font=("Segoe UI", 10), command=lambda t=t: select_and_show(t))
            btn.grid(row=0, column=i, padx=6)
        chart_win.wait_window()
        chart_type = selected_type.get()
        if not chart_type:
            return
        # Prepare data for pie charts: by category and by description
        category = defaultdict(float)
        description = defaultdict(float)
        for exp in self.expenses:
            if len(exp) < 4:
                continue
            type_, amount, cat, desc = exp[0], exp[1], exp[2], exp[3]
            if type_ != chart_type:
                continue
            try:
                amount = float(amount)
            except:
                continue
            category[cat] += amount
            description[desc] += amount
        if not category and not description:
            messagebox.showinfo("No Data", f"No {chart_type.lower()} data to display charts.")
            return
        # Show two pie charts: by category and by description
        import math
        n_charts = int(bool(category)) + int(bool(description))
        plt.figure(figsize=(7 * n_charts, 6))
        plot_idx = 1
        if category:
            plt.subplot(1, n_charts, plot_idx)
            plt.pie(category.values(), labels=category.keys(), autopct='%1.1f%%', startangle=140, textprops={'fontsize': 11})
            plt.title(f"{chart_type}s by Category", fontsize=14, fontweight='bold')
            plt.axis('equal')
            plot_idx += 1
        if description:
            plt.subplot(1, n_charts, plot_idx)
            # Only show non-empty descriptions
            desc_labels = [d if d else '(No Description)' for d in description.keys()]
            plt.pie(description.values(), labels=desc_labels, autopct='%1.1f%%', startangle=140, textprops={'fontsize': 11})
            plt.title(f"{chart_type}s by Description", fontsize=14, fontweight='bold')
            plt.axis('equal')
        plt.tight_layout()
        plt.show()

    def edit_expense(self, event=None):
        from tkinter import simpledialog, Toplevel
        from datetime import datetime

        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select at least one entry to edit.")
            return

        # Create edit window
        edit_win = Toplevel(self.root)
        edit_win.title("Edit Entries")
        edit_win.geometry("400x300")
        edit_win.grab_set()  # Make window modal

        # Get values from first selected item for default values
        values = self.tree.item(selected[0], 'values')
        # Defensive: fill missing fields with defaults
        values = list(values) + ["", "", "", "", "", "", ""]
        type_var = tk.StringVar(value=values[0] if values[0] else "Expense")
        amount_var = tk.StringVar(value=values[1] if values[1] else "")
        category_var = tk.StringVar(value=values[2] if values[2] else "")
        desc_var = tk.StringVar(value=values[3] if values[3] else "")
        date_var = tk.StringVar(value=values[4] if values[4] else datetime.now().strftime("%Y-%m-%d"))
        recurring_var = tk.BooleanVar(value=(values[5] == "Yes"))
        freq_var = tk.StringVar(value=values[6] if values[6] else "Month")

        # Create entry fields
        tk.Label(edit_win, text="Type:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Combobox(edit_win, textvariable=type_var, values=["Expense", "Income", "Investment", "Saving"], 
                    state="readonly").grid(row=0, column=1, padx=5, pady=5)

        tk.Label(edit_win, text="Amount:").grid(row=1, column=0, padx=5, pady=5)
        tk.Entry(edit_win, textvariable=amount_var).grid(row=1, column=1, padx=5, pady=5)

        tk.Label(edit_win, text="Category:").grid(row=2, column=0, padx=5, pady=5)
        tk.Entry(edit_win, textvariable=category_var).grid(row=2, column=1, padx=5, pady=5)

        tk.Label(edit_win, text="Description:").grid(row=3, column=0, padx=5, pady=5)
        tk.Entry(edit_win, textvariable=desc_var).grid(row=3, column=1, padx=5, pady=5)

        tk.Label(edit_win, text="Date (YYYY-MM-DD):").grid(row=4, column=0, padx=5, pady=5)
        tk.Entry(edit_win, textvariable=date_var).grid(row=4, column=1, padx=5, pady=5)

        tk.Checkbutton(edit_win, text="Recurring", variable=recurring_var).grid(row=5, column=0, pady=5)
        ttk.Combobox(edit_win, textvariable=freq_var, values=["Day", "Week", "Month"], 
                    state="readonly").grid(row=5, column=1, pady=5)

        def apply_changes():
            try:
                amount = float(amount_var.get())
            except ValueError:
                messagebox.showwarning("Input Error", "Amount must be a number.")
                return

            try:
                datetime.strptime(date_var.get(), "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Input Error", "Date must be in YYYY-MM-DD format.")
                return

            type_ = type_var.get()
            category = category_var.get()
            desc = desc_var.get()
            date = date_var.get()
            recurring = "Yes" if recurring_var.get() else "No"
            freq = freq_var.get() if recurring_var.get() else ""

            if not all([type_, amount, category, date]):
                messagebox.showwarning("Input Error", "All fields except Description are required.")
                return

            # Update all selected items
            for item in selected:
                old_values = self.tree.item(item, 'values')
                # Create new values in same order as tree columns: Type, Amount, Category, Description, Date, Recurring, Frequency
                new_values = [type_, str(amount), category, desc, date, recurring, freq]
                # Update in expenses list (match by string representation)
                found = False
                for idx, exp in enumerate(self.expenses):
                    if tuple(map(str, exp)) == tuple(map(str, old_values)):
                        self.expenses[idx] = new_values
                        found = True
                        break
                # If not found, try to update the first matching by amount, category, desc, date (fallback for legacy rows)
                if not found:
                    for idx, exp in enumerate(self.expenses):
                        if (str(exp[1]) == str(old_values[1]) and exp[2] == old_values[2] and exp[3] == old_values[3] and exp[4] == old_values[4]):
                            self.expenses[idx] = new_values
                            break
                # Update in tree
                self.tree.item(item, values=new_values)

            self.save_expenses()
            self.update_total()
            edit_win.destroy()
            messagebox.showinfo("Success", f"Updated {len(selected)} entries.")

        # Buttons
        button_frame = tk.Frame(edit_win)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        tk.Button(button_frame, text="Apply to Selected", command=apply_changes).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=edit_win.destroy).pack(side=tk.LEFT, padx=5)

    def update_total(self):
        total_expense = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Expense")
        total_income = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Income")
        total_investment = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Investment")
        total_saving = sum(float(exp[1]) for exp in self.expenses if exp[0] == "Saving")
        money_left_si = total_income - total_expense - total_investment - total_saving
        balance_money = total_income - total_expense - total_investment - total_saving
        self.total_label.config(text=(
            f"Expenses: \u20B9{total_expense:,.2f}\n"
            f"Income: \u20B9{total_income:,.2f}\n"
            f"Saving: \u20B9{total_saving:,.2f}"
        ))
        self.investment_label.config(text=f"Investment: \u20B9{total_investment:,.2f}")
        self.money_left_label.config(text=f"Saved Money: \u20B9{total_saving:,.2f}")
        self.balance_label.config(text=f"Balance Money: \u20B9{balance_money:,.2f}")

    def save_expenses(self):
        with open(self.file_name, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Type", "Amount", "Category", "Description", "Date", "Recurring", "Frequency"])
            writer.writerows(self.expenses)

    def load_expenses(self):
        from datetime import datetime, timedelta
        self.expenses = []
        today = datetime.now().date()
        if os.path.exists(self.file_name):
            try:
                with open(self.file_name, 'r', newline='', encoding='utf-8') as f:
                    rows = list(csv.reader(f))
            except UnicodeDecodeError:  # file saved by an earlier version
                with open(self.file_name, 'r', newline='') as f:
                    rows = list(csv.reader(f))
            if rows:
                if rows and (rows[0] == ["Type", "Amount", "Category", "Description", "Date", "Recurring", "Frequency"] or rows[0] == ["Type", "Amount", "Category", "Description", "Date", "Recurring"]):
                    rows = rows[1:]
                # Upgrade old rows to new format
                for exp in rows:
                    if len(exp) == 6:
                        exp.append("")
                    if len(exp) == 7:
                        self.expenses.append(exp)
                        self.tree.insert('', 'end', values=exp)
        # Auto-add recurring entries if needed
        self.auto_add_recurring(today)
        self.update_total()

    def auto_add_recurring(self, today):
        from datetime import datetime, timedelta
        import calendar
        new_entries = []
        for exp in self.expenses:
            type_, amount, category, desc, last_date, recurring, freq = exp
            if recurring != "Yes" or not freq:
                continue
            try:
                last_dt = datetime.strptime(last_date, "%Y-%m-%d").date()
            except:
                continue
            next_dt = last_dt
            while True:
                if freq == "Day":
                    next_dt = next_dt + timedelta(days=1)
                elif freq == "Week":
                    next_dt = next_dt + timedelta(weeks=1)
                elif freq == "Month":
                    y, m = next_dt.year, next_dt.month
                    m += 1
                    if m > 12:
                        m = 1
                        y += 1
                    d = min(next_dt.day, calendar.monthrange(y, m)[1])
                    next_dt = datetime(y, m, d).date()
                else:
                    break
                if next_dt > today:
                    break
                already = any(
                    e[0] == type_ and e[1] == amount and e[2] == category and e[3] == desc and e[4] == next_dt.strftime("%Y-%m-%d")
                    for e in self.expenses + new_entries
                )
                if not already:
                    new_entry = [type_, amount, category, desc, next_dt.strftime("%Y-%m-%d"), "Yes", freq]
                    new_entries.append(new_entry)
        for entry in new_entries:
            self.expenses.append(entry)
            self.tree.insert('', 'end', values=entry)
        if new_entries:
            self.save_expenses()

    def clear_all_data(self):
        if messagebox.askyesno("Clear All Data", "Are you sure you want to delete all expenses?"):
            self.expenses = []
            for item in self.tree.get_children():
                self.tree.delete(item)
            self.save_expenses()
            self.update_total()

    def export_data(self):
        import pandas as pd
        from tkinter.filedialog import asksaveasfilename
        if not self.expenses:
            messagebox.showinfo("Export Data", "No data to export.")
            return
        file_path = asksaveasfilename(title="Export Data", defaultextension=".csv", filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx")])
        if not file_path:
            return
        columns = ["Type", "Amount", "Category", "Description", "Date", "Recurring", "Frequency"]
        df = pd.DataFrame(self.expenses, columns=columns)
        try:
            if file_path.endswith('.csv'):
                df.to_csv(file_path, index=False)
            else:
                df.to_excel(file_path, index=False)
            messagebox.showinfo("Export Complete", f"Data exported to {file_path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
