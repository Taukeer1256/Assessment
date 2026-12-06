
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "cityfurnish.db"
SQL_PATH = BASE_DIR / "sql" / "channel_analysis.sql"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

if not DB_PATH.exists():
    raise FileNotFoundError(DB_PATH)

if not SQL_PATH.exists():
    raise FileNotFoundError(SQL_PATH)

with sqlite3.connect(DB_PATH) as conn:

    query = SQL_PATH.read_text(encoding="utf-8")

    result = pd.read_sql_query(query, conn)

    print("\nPART A - QUESTION 3")
    print("Acquisition Channel Performance")
    print("=" * 80)

    print(result.to_string(index=False))

    output_file = OUTPUT_DIR / "channel_analysis.csv"

    result.to_csv(output_file, index=False)

    print("\n" + "=" * 80)
    print("BEST PERFORMING CHANNELS")
    print("=" * 80)

    valid_payments = result.dropna(
        subset=["payment_success_rate"]
    )

    valid_duration = result.dropna(
        subset=["avg_rental_duration_days"]
    )

    if not valid_payments.empty:

        best_payment = valid_payments.loc[
            valid_payments["payment_success_rate"].idxmax()
        ]

        print("\nBest Payment Success Rate:")
        print(
            "Channel:",
            best_payment["acquisition_channel"]
        )
        print(
            "Success Rate:",
            best_payment["payment_success_rate"],
            "%"
        )

    if not valid_duration.empty:

        best_duration = valid_duration.loc[
            valid_duration["avg_rental_duration_days"].idxmax()
        ]

        print("\nLongest Average Rental Duration:")
        print(
            "Channel:",
            best_duration["acquisition_channel"]
        )
        print(
            "Average Duration:",
            best_duration["avg_rental_duration_days"],
            "days"
        )

    print("\nResults saved successfully!")
    print(f"Output: {output_file}")
