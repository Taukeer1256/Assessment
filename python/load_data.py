
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "cityfurnish.db"

tables = ["customers", "rentals", "payments"]

# Check all datasets before importing
for table in tables:
    file_path = DATA_DIR / f"{table}.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

# Create SQLite database
with sqlite3.connect(DB_PATH) as conn:

    for table in tables:

        file_path = DATA_DIR / f"{table}.csv"

        df = pd.read_csv(file_path)

        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(" ", "_")
        )

        df.to_sql(
            table,
            conn,
            if_exists="replace",
            index=False
        )

        print("\n" + "=" * 60)
        print(f"TABLE: {table.upper()}")
        print("=" * 60)

        print(f"File: {file_path.name}")
        print(f"Total rows: {len(df)}")
        print(f"Total columns: {len(df.columns)}")

        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nSample records:")
        print(df.head().to_string(index=False))

        print("\nMissing values:")
        print(df.isnull().sum())

        print("\nData types:")
        print(df.dtypes)

print("\n" + "=" * 60)
print("Database created successfully!")
print(f"Database location: {DB_PATH}")
print("=" * 60)
