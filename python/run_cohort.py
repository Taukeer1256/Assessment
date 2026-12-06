
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "cityfurnish.db"
SQL_PATH = BASE_DIR / "sql" / "cohort_analysis.sql"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database missing: {DB_PATH}")

if not SQL_PATH.exists():
    raise FileNotFoundError(f"SQL file missing: {SQL_PATH}")

with sqlite3.connect(DB_PATH) as conn:

    query = SQL_PATH.read_text(encoding="utf-8")

    result = pd.read_sql_query(query, conn)

    print("\nPART A - QUESTION 2")
    print("Customer Cohort Analysis")
    print("=" * 60)

    print(result.to_string(index=False))

    output_file = OUTPUT_DIR / "cohort_analysis.csv"

    result.to_csv(output_file, index=False)

    print("\nResults saved successfully!")
    print(f"Output: {output_file}")
