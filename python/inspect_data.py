
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "cityfurnish.db"

with sqlite3.connect(DB_PATH) as conn:

    queries = {
        "Rental Status Values": """
            SELECT status, COUNT(*) AS total
            FROM rentals
            GROUP BY status
        """,

        "Payment Status Values": """
            SELECT status, COUNT(*) AS total
            FROM payments
            GROUP BY status
        """,

        "Customer Signup Date Range": """
            SELECT
                MIN(signup_date) AS earliest,
                MAX(signup_date) AS latest
            FROM customers
        """,

        "Rental Date Range": """
            SELECT
                MIN(start_date) AS earliest_start,
                MAX(start_date) AS latest_start,
                MAX(end_date) AS latest_end
            FROM rentals
        """,

        "Payment Date Range": """
            SELECT
                MIN(payment_date) AS earliest,
                MAX(payment_date) AS latest
            FROM payments
        """
    }

    for title, query in queries.items():

        print("\n" + "=" * 60)
        print(title)
        print("=" * 60)

        result = pd.read_sql_query(query, conn)

        print(result.to_string(index=False))
