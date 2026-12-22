"""Extract a CSV, clean it, and load a star schema into SQLite."""
import csv, sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE dim_date (id INTEGER PRIMARY KEY, day TEXT UNIQUE, month TEXT);
CREATE TABLE dim_item (id INTEGER PRIMARY KEY, name TEXT UNIQUE, category TEXT);
CREATE TABLE dim_customer (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE fact_sales (date_id INT, item_id INT, customer_id INT, qty INT, amount INT);
"""


def extract(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def transform(rows):
    for r in rows:
        r = {k: v.strip() for k, v in r.items()}
        if r["qty"] and r["price"]:
            yield {**r, "category": r["category"].title(), "qty": int(r["qty"]), "price": int(r["price"])}


def key(db, table, column, value, extra=()):
    db.execute(f"INSERT OR IGNORE INTO {table} VALUES ({','.join('?' * (2 + len(extra)))})", (None, value, *extra))
    return db.execute(f"SELECT id FROM {table} WHERE {column} = ?", (value,)).fetchone()[0]


def load(rows):
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    for r in rows:
        db.execute("INSERT INTO fact_sales VALUES (?,?,?,?,?)", (
            key(db, "dim_date", "day", r["date"], (r["date"][:7],)),
            key(db, "dim_item", "name", r["item"], (r["category"],)),
            key(db, "dim_customer", "name", r["student"]), r["qty"], r["qty"] * r["price"]))
    return db


REPORT = """SELECT month, category, SUM(amount) FROM fact_sales
JOIN dim_date d ON d.id = date_id JOIN dim_item i ON i.id = item_id GROUP BY 1, 2 ORDER BY 1, 2"""


def pipeline(path=Path(__file__).parent / "sales.csv"):
    return load(transform(extract(path))).execute(REPORT).fetchall()


if __name__ == "__main__":
    for row in pipeline():
        print(*row)
