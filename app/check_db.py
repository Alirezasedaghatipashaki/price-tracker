import sqlite3

conn = sqlite3.connect("data/prices.db")

products_count = conn.execute(
    "SELECT COUNT(*) FROM products"
).fetchone()[0]

prices_count = conn.execute(
    "SELECT COUNT(*) FROM prices"
).fetchone()[0]

print("Products:", products_count)
print("Prices:", prices_count)

conn.close()