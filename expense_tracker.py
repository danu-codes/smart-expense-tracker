import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import json
import csv
import os
from datetime import datetime
from collections import defaultdict
import matplotlib.pyplot as plt

DATA_FILE = "expenses.json"
CATEGORIES = ["Food", "Travel", "Bills", "Shopping", "Entertainment", "Other"]

def load_expenses():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            for entry in data:
                if "category" not in entry:
                    entry["category"] = "Other"
            return data
    return []

def save_expenses(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Expense Tracker v2.1")
        self.root.geometry("700x510")
        self.root.resizable(False, False)
        self.expenses = load_expenses()

        # --- Top Title ---
        title = tk.Label(root, text="Daily Expense Tracker", font=("Arial", 16, "bold"), fg="#2c3e50")
        title.pack(pady=10)

        # --- Input Frame ---
        input_frame = tk.Frame(root)
        input_frame.pack(pady=5)

        tk.Label(input_frame, text="Item:").grid(row=0, column=0, padx=4, sticky="w")
        self.item_entry = tk.Entry(input_frame, width=18, font=("Arial", 10))
        self.item_entry.grid(row=0, column=1, padx=4)

        tk.Label(input_frame, text="Category:").grid(row=0, column=2, padx=4, sticky="w")
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.category_dropdown = ttk.Combobox(input_frame, textvariable=self.category_var, values=CATEGORIES, state="readonly", width=13)
        self.category_dropdown.grid(row=0, column=3, padx=4)

        tk.Label(input_frame, text="Amount (LKR):").grid(row=0, column=4, padx=4, sticky="w")
        self.amount_entry = tk.Entry(input_frame, width=12, font=("Arial", 10))
        self.amount_entry.grid(row=0, column=5, padx=4)

        add_btn = tk.Button(input_frame, text="Add Expense", bg="#27ae60", fg="white", font=("Arial", 9, "bold"), command=self.add_expense)
        add_btn.grid(row=0, column=6, padx=6)

                # --- Filter & Search Frame ---
        filter_frame = tk.Frame(root)
        filter_frame.pack(fill="x", padx=20, pady=(10, 0))

        tk.Label(filter_frame, text="Category:", font=("Arial", 9)).pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        filter_box = ttk.Combobox(filter_frame, textvariable=self.filter_var, values=["All"] + CATEGORIES, state="readonly", width=13)
        filter_box.pack(side="left", padx=(4, 15))
        filter_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

        tk.Label(filter_frame, text="Search:", font=("Arial", 9)).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh_table())
        search_entry = tk.Entry(filter_frame, textvariable=self.search_var, width=20, font=("Arial", 9))
        search_entry.pack(side="left", padx=4)

        clear_search_btn = tk.Button(filter_frame, text="Clear", font=("Arial", 8), command=lambda: self.search_var.set(""))
        clear_search_btn.pack(side="left", padx=2)

        tk.Label(filter_frame, text="(Double-click row to edit)", font=("Arial", 8, "italic"), fg="#7f8c8d").pack(side="right")

        # --- Table (Treeview) ---
        columns = ("Date", "Item", "Category", "Amount")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=12)
        self.tree.heading("Date", text="Date")
        self.tree.heading("Item", text="Item")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Amount", text="Amount (LKR)")
        self.tree.column("Date", width=105, anchor="center")
        self.tree.column("Item", width=285, anchor="w")
        self.tree.column("Category", width=120, anchor="center")
        self.tree.column("Amount", width=130, anchor="e")
        self.tree.pack(pady=10, padx=20, fill="x")

        # Allow double-clicking a row to edit it directly
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

        # --- Bottom Frame (Total & Action Buttons) ---
        bottom_frame = tk.Frame(root)
        bottom_frame.pack(fill="x", padx=20, pady=5)

        self.total_label = tk.Label(bottom_frame, text="Total Spent: LKR 0.00", font=("Arial", 12, "bold"), fg="#e74c3c")
        self.total_label.pack(side="left")

        del_btn = tk.Button(bottom_frame, text="Delete Selected", bg="#c0392b", fg="white", command=self.delete_selected)
        del_btn.pack(side="right", padx=3)

        edit_btn = tk.Button(bottom_frame, text="Edit Selected", bg="#f39c12", fg="white", font=("Arial", 9, "bold"), command=self.edit_selected)
        edit_btn.pack(side="right", padx=3)

        export_btn = tk.Button(bottom_frame, text="Export CSV", bg="#2980b9", fg="white", command=self.export_csv)
        export_btn.pack(side="right", padx=3)

        chart_btn = tk.Button(bottom_frame, text="Pie Chart View", bg="#8e44ad", fg="white", font=("Arial", 9, "bold"), command=self.show_pie_chart)
        chart_btn.pack(side="right", padx=3)

        self.refresh_table()

    def _find_selected_index(self):
        selected = self.tree.selection()
        if not selected:
            return None
        values = self.tree.item(selected[0], "values")
        for i, entry in enumerate(self.expenses):
            if (entry["date"] == values[0] and
                entry["item"] == values[1] and
                entry["category"] == values[2] and
                f"{entry['amount']:,.2f}" == values[3]):
                return i
        return None

    def add_expense(self):
        item = self.item_entry.get().strip()
        category = self.category_var.get()
        amount_text = self.amount_entry.get().strip()

        if not item or not amount_text:
            messagebox.showwarning("Missing Info", "Please enter both an item name and an amount.")
            return

        try:
            amount = float(amount_text)
        except ValueError:
            messagebox.showerror("Invalid Amount", "Please enter a valid number for the amount.")
            return

        today = datetime.now().strftime("%Y-%m-%d")
        self.expenses.append({"date": today, "item": item, "category": category, "amount": amount})
        save_expenses(self.expenses)

        self.item_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.refresh_table()

    def edit_selected(self):
        index = self._find_selected_index()
        if index is None:
            messagebox.showinfo("Select Item", "Please click an expense in the table to edit.")
            return

        entry = self.expenses[index]

        # Create popup edit window
        edit_win = tk.Toplevel(self.root)
        edit_win.title("Edit Expense")
        edit_win.geometry("330x220")
        edit_win.resizable(False, False)
        edit_win.grab_set()  # Focus modal window

        tk.Label(edit_win, text="Date (YYYY-MM-DD):").grid(row=0, column=0, padx=12, pady=10, sticky="w")
        date_entry = tk.Entry(edit_win, width=22)
        date_entry.insert(0, entry["date"])
        date_entry.grid(row=0, column=1, padx=8, pady=10)

        tk.Label(edit_win, text="Item:").grid(row=1, column=0, padx=12, pady=8, sticky="w")
        item_entry = tk.Entry(edit_win, width=22)
        item_entry.insert(0, entry["item"])
        item_entry.grid(row=1, column=1, padx=8, pady=8)

        tk.Label(edit_win, text="Category:").grid(row=2, column=0, padx=12, pady=8, sticky="w")
        cat_var = tk.StringVar(value=entry["category"])
        cat_dropdown = ttk.Combobox(edit_win, textvariable=cat_var, values=CATEGORIES, state="readonly", width=19)
        cat_dropdown.grid(row=2, column=1, padx=8, pady=8)

        tk.Label(edit_win, text="Amount (LKR):").grid(row=3, column=0, padx=12, pady=8, sticky="w")
        amount_entry = tk.Entry(edit_win, width=22)
        amount_entry.insert(0, str(entry["amount"]))
        amount_entry.grid(row=3, column=1, padx=8, pady=8)

        def save_changes():
            new_date = date_entry.get().strip()
            new_item = item_entry.get().strip()
            new_cat = cat_var.get()
            new_amount_text = amount_entry.get().strip()

            if not new_date or not new_item or not new_amount_text:
                messagebox.showwarning("Missing Info", "All fields are required.", parent=edit_win)
                return

            try:
                new_amount = float(new_amount_text)
            except ValueError:
                messagebox.showerror("Invalid Amount", "Please enter a valid number for the amount.", parent=edit_win)
                return

            self.expenses[index] = {
                "date": new_date,
                "item": new_item,
                "category": new_cat,
                "amount": new_amount
            }
            save_expenses(self.expenses)
            self.refresh_table()
            edit_win.destroy()

        btn_frame = tk.Frame(edit_win)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=12)

        tk.Button(btn_frame, text="Save Changes", bg="#27ae60", fg="white", font=("Arial", 9, "bold"), command=save_changes).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Cancel", command=edit_win.destroy).pack(side="left", padx=6)

    def delete_selected(self):
        index = self._find_selected_index()
        if index is None:
            messagebox.showinfo("Select Item", "Please click an expense in the table to delete.")
            return

        entry = self.expenses[index]
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete this expense?\n\n"
            f"Item: {entry['item']}\n"
            f"Amount: LKR {entry['amount']:,.2f}"
        )

        if confirm:
            del self.expenses[index]
            save_expenses(self.expenses)
            self.refresh_table()


    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        selected_filter = self.filter_var.get()
        search_query = self.search_var.get().strip().lower()
        total = 0.0
        for entry in self.expenses:
            matches_category = (selected_filter == "All" or entry["category"] == selected_filter)
            matches_search = (search_query in entry["item"].lower())
            if matches_category and matches_search:
                self.tree.insert("", tk.END, values=(entry["date"], entry["item"], entry["category"], f"{entry['amount']:,.2f}"))
                total += entry["amount"]
        self.total_label.config(text=f"Total Spent: LKR {total:,.2f}")


    def show_pie_chart(self):
        if not self.expenses:
            messagebox.showinfo("No Data", "Add some expenses first to view the pie chart!")
            return

        totals = defaultdict(float)
        for entry in self.expenses:
            totals[entry["category"]] += entry["amount"]

        labels = list(totals.keys())
        amounts = list(totals.values())
        grand_total = sum(amounts)

        def make_autopct(values):
            def my_autopct(pct):
                val = pct * sum(values) / 100.0
                return f"{pct:.1f}%\n(LKR {val:,.0f})"
            return my_autopct

        plt.figure(figsize=(7, 5))
        plt.pie(amounts, labels=labels, autopct=make_autopct(amounts), startangle=140, shadow=False)
        plt.title(f"Expenses by Category\nTotal: LKR {grand_total:,.2f}", fontsize=13, fontweight="bold")
        plt.axis("equal")
        plt.tight_layout()
        plt.show()

    def export_csv(self):
        if not self.expenses:
            messagebox.showinfo("No Data", "No expenses to export.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if not file_path:
            return
        with open(file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Item", "Category", "Amount (LKR)"])
            for entry in self.expenses:
                writer.writerow([entry["date"], entry["item"], entry["category"], entry["amount"]])
        messagebox.showinfo("Export Successful", f"Saved to {file_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()
