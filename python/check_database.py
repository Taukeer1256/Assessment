import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

conn = sqlite3.connect(BASE_DIR / "cityfurnish.db")

for table in ["customers", "rentals", "payments"]:
    print(f"\n--- {table.upper()} ---")

    df = pd.read_sql_query(
        f"SELECT * FROM {table} LIMIT 5",
        conn
    )

    print(df.to_string(index=False))

    count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"Total records: {count}")

conn.close()