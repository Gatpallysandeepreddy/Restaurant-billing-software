# db_utils.py
import sqlite3

def init_db():
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    # Menu Table
    c.execute('''CREATE TABLE IF NOT EXISTS menu (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_name TEXT,
                    category TEXT,
                    price REAL,
                    gst REAL
                )''')
    # Orders Table
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_type TEXT,
                    total_amount REAL,
                    gst REAL,
                    discount REAL,
                    payment_method TEXT,
                    datetime TEXT
                )''')
    # Order Items Table
    c.execute('''CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER,
                    item_id INTEGER,
                    quantity INTEGER,
                    FOREIGN KEY(order_id) REFERENCES orders(id),
                    FOREIGN KEY(item_id) REFERENCES menu(id)
                )''')
    conn.commit()
    conn.close()
