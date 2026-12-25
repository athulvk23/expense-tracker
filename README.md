# Expense Tracker

A desktop app in Python and Tkinter for expenses, income, investments and savings.

## What it is for

See where your money goes each month without giving your data to an online service. Everything stays in a file on your computer.

## Features

- Quick presets for common categories and amounts
- Recurring entries added automatically by day, week or month
- Bank statement import from CSV or Excel, with automatic categories
- Monthly and category summary, pie charts, and CSV or Excel export

## Screenshots

**Entries and totals**

![Entries and totals](docs/screenshots/expense-tracker-1-main.png)

**Charts**

![Charts](docs/screenshots/expense-tracker-2-charts.png)

All names and figures in the screenshots are made up.

## Run

You need Python 3.

```bash
pip install pandas openpyxl matplotlib
python expense_tracker.py
```

## How to use it

1. Choose a type and category, or press a preset. Enter the amount and date, then press **Add Entry**.
2. Double-click an entry to edit it, or select it and press **Delete Selected**.
3. **Import Statement** needs columns for amount, date and description. Check the categories it picks.
4. **Show Summary** and **Show Charts** break the totals down.

Entries are saved in `expenses.csv` in the folder you start the app from. That file is ignored by Git, so your data is never uploaded.

## Test

```bash
pip install pytest
python -m pytest
```

## AI used

**Inside the app:** none. Import categories use keyword rules.

**To build it:** [Claude Code](https://claude.com/claude-code) with Claude Opus 5.6 was used to fix saving, editing and import categories, write the tests and prepare this documentation.
