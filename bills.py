# Export bills
import pandas as pd
import sqlite3

def export_bills():
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT * FROM orders", conn)
    df.to_csv('sales_report.csv', index=False)
    conn.close()
