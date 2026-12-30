# Smart Expense Tracker (v2.1)

A lightweight, beginner-friendly desktop Expense Tracker built with Python and Tkinter. Easily log daily expenses by category, search and filter in real time, edit or safely delete entries, visualize spending with an interactive pie chart, and export your data to CSV for Excel.

## Features

- **Add, Edit & Delete Expenses:** Log items with date, category, and amount (LKR). Double-click any row (or click **Edit Selected**) to update an entry, and get a confirmation dialog before deleting.
- **Categories & Filtering:** Organize spending across *Food, Travel, Bills, Shopping, Entertainment,* and *Other*, with instant category filtering.
- **Live Search Bar:** Filter expenses in real time by typing the item name, with live subtotal updates.
- **Pie Chart Analytics:** Click **Pie Chart View** to generate a visual breakdown by category showing both percentages and exact LKR amounts.
- **Export to CSV:** Export all recorded expenses into a `.csv` file compatible with Microsoft Excel or Google Sheets.
- **Local Persistence:** Automatically saves all entries locally to `expenses.json` so your data stays intact between sessions.

## Prerequisites

- Python 3.8 or higher
- `matplotlib` (for the pie chart view)

## Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/danu-codes/smart-expense-tracker.git](https://github.com/danu-codes/smart-expense-tracker.git)
   cd smart-expense-tracker
   ```

2. **Install dependencies:**
   ```bash
   py -m pip install matplotlib
   ```
   *(Use `python -m pip install matplotlib` or `pip install matplotlib` depending on your setup.)*

3. **Run the application:**
   ```bash
   py expense_tracker.py
   ```

## Building a Standalone Windows `.exe`

To package this app into a single Windows executable using PyInstaller:

```bash
py -m pip install pyinstaller
py -m PyInstaller --onefile --windowed expense_tracker.py
```

The standalone executable will be generated inside the `dist/` folder.

## License

This project is open source and available under the [MIT License](LICENSE).
