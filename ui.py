# main_ui.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import sqlite3
from datetime import datetime

# Load menu from database
def load_menu():
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT * FROM menu", conn)
    conn.close()
    return df

menu_df = load_menu()

def calculate_bill(cart, discount=0):
    subtotal = sum(item['price'] * item['qty'] for item in cart)
    gst = subtotal * 0.05
    total = subtotal + gst - discount
    return subtotal, gst, total

def save_order(order_type, cart, payment_method, discount=0):
    subtotal, gst, total = calculate_bill(cart, discount)
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute('''INSERT INTO orders (order_type, total_amount, gst, discount, payment_method, datetime)
                 VALUES (?, ?, ?, ?, ?, ?)''', (order_type, total, gst, discount, payment_method, now))
    order_id = c.lastrowid
    for item in cart:
        c.execute('''INSERT INTO order_items (order_id, item_id, quantity)
                     VALUES (?, ?, ?)''', (order_id, item['id'], item['qty']))
    conn.commit()
    conn.close()

class BillingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Restaurant Billing")
        self.cart = []
        self.discount = 0

        # Order type
        self.order_type = tk.StringVar(value='Dine-In')
        ttk.Label(root, text='Order Type:').pack()
        ttk.Combobox(root, textvariable=self.order_type, values=['Dine-In', 'Takeaway']).pack()

        # Menu Table
        self.menu_tree = ttk.Treeview(root, columns=('Name', 'Price'), show='headings')
        self.menu_tree.heading('Name', text='Name')
        self.menu_tree.heading('Price', text='Price')
        for _, row in menu_df.iterrows():
            self.menu_tree.insert('', 'end', values=(row['item_name'], row['price']))
        self.menu_tree.pack()

        # Quantity Entry
        ttk.Label(root, text='Quantity:').pack()
        self.qty_var = tk.IntVar(value=1)
        ttk.Entry(root, textvariable=self.qty_var).pack()

        # Add to Order Button
        ttk.Button(root, text='Add to Order', command=self.add_to_order).pack()

        # Running Total Label
        self.total_var = tk.StringVar(value='Total: 0')
        ttk.Label(root, textvariable=self.total_var).pack()

        # Payment Method
        self.payment_var = tk.StringVar(value='Cash')
        ttk.Combobox(root, textvariable=self.payment_var, values=['Cash', 'Card', 'UPI']).pack()

        # Discount Entry
        ttk.Label(root, text='Discount:').pack()
        self.discount_var = tk.DoubleVar(value=0)
        ttk.Entry(root, textvariable=self.discount_var).pack()

        # Generate Bill Button
        ttk.Button(root, text='Generate Bill', command=self.generate_bill).pack()

    def add_to_order(self):
        selected = self.menu_tree.selection()
        if selected:
            idx = self.menu_tree.index(selected)
            row = menu_df.iloc[idx]
            item = {
                'id': row['id'],
                'name': row['item_name'],
                'price': row['price'],
                'qty': self.qty_var.get()
            }
            self.cart.append(item)
            subtotal, gst, total = calculate_bill(self.cart, self.discount_var.get())
            self.total_var.set(f'Total: {total:.2f}')

    def generate_bill(self):
        if not self.cart:
            messagebox.showerror("Error", "Add items first!")
            return
        payment_method = self.payment_var.get()
        self.discount = self.discount_var.get()
        save_order(self.order_type.get(), self.cart, payment_method, self.discount)
        messagebox.showinfo("Bill Generated", f"Bill Saved! Total: {self.total_var.get()}")

if __name__ == '__main__':
    root = tk.Tk()
    app = BillingApp(root)
    root.mainloop()
