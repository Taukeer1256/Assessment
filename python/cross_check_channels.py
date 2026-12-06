"""
Cross-check the SQL channel analysis (sql/channel_analysis.sql) using pandas.

What it does
  1. Reads the three original CSVs from data/.
  2. Recalculates, for every acquisition channel:
       - total payments, successful payments, payment success rate
       - closed rentals and average closed-rental duration (days)
  3. Compares the result with outputs/channel_analysis.csv (your SQL output).

It only READS files and PRINTS the comparison. It does not write or change anything.

Run from anywhere:  python python/cross_check_channels.py
(Save this file in your project's python/ folder, next to your other scripts.)
"""
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent  # project root
DATA_DIR = BASE_DIR / "data"
SQL_OUTPUT = BASE_DIR / "outputs" / "channel_analysis.csv"

# ---------------------------------------------------------------- load data
customers = pd.read_csv(DATA_DIR / "customers.csv")
rentals = pd.read_csv(
    DATA_DIR / "rentals.csv",
    parse_dates=["start_date", "end_date"],
)
payments = pd.read_csv(DATA_DIR / "payments.csv")

integrity_errors = []
for table_name, frame, key in (
    ("customers", customers, "customer_id"),
    ("rentals", rentals, "rental_id"),
    ("payments", payments, "payment_id"),
):
    if key not in frame.columns:
        integrity_errors.append(
            f"missing primary-key column {key} in {table_name}"
        )
        continue
    missing_keys = int(frame[key].isna().sum())
    duplicate_keys = int(frame[key].duplicated().sum())
    if missing_keys:
        integrity_errors.append(
            f"{missing_keys} missing {key} value(s) in {table_name}"
        )
    if duplicate_keys:
        integrity_errors.append(
            f"{duplicate_keys} duplicate {key} value(s) in {table_name}"
        )

if integrity_errors:
    print("DATA QUALITY: ERRORS FOUND")
    for error in integrity_errors:
        print(f"  ERROR: {error}")
    raise SystemExit(2)

# Same cleaning as the SQL (LOWER(TRIM(status)))
rentals["status"] = rentals["status"].str.strip().str.lower()
payments["status"] = payments["status"].str.strip().str.lower()

orphan_rentals = (~payments["rental_id"].isin(rentals["rental_id"])).sum()
orphan_customers = (~rentals["customer_id"].isin(customers["customer_id"])).sum()
if orphan_rentals or orphan_customers:
    print("DATA QUALITY: ERRORS FOUND")
    if orphan_rentals:
        print(
            f"  ERROR: {orphan_rentals} payment(s) reference unknown "
            "rental_id values"
        )
    if orphan_customers:
        print(
            f"  ERROR: {orphan_customers} rental(s) reference unknown "
            "customer_id values"
        )
    raise SystemExit(2)

# ------------------------------------------- 1. payment success rate by channel
# Each payment -> its rental -> that rental's customer -> the customer's channel
pay = (
    payments
    .merge(
        rentals[["rental_id", "customer_id"]],
        on="rental_id",
        how="left",
        validate="many_to_one",
    )
    .merge(
        customers[["customer_id", "channel"]],
        on="customer_id",
        how="left",
        validate="many_to_one",
    )
)

# Safety checks: the joins must not duplicate or lose payments
assert len(pay) == len(payments), "Join changed the number of payments!"
assert pay["channel"].notna().all(), "Some payments have no channel!"

pay_summary = pay.groupby("channel").agg(
    total_payments=("payment_id", "count"),
    successful_payments=("status", lambda status: (status == "success").sum()),
)
pay_summary["payment_success_rate"] = (
    100 * pay_summary["successful_payments"] / pay_summary["total_payments"]
)

# ------------------------------------- 2. average duration of CLOSED rentals
# Active rentals have no end_date yet, so they are excluded (same as the SQL).
closed = rentals[
    (rentals["status"] == "closed")
    & rentals["end_date"].notna()
    & (rentals["end_date"] >= rentals["start_date"])
].merge(
    customers[["customer_id", "channel"]],
    on="customer_id",
    how="left",
    validate="many_to_one",
)

closed["duration_days"] = (closed["end_date"] - closed["start_date"]).dt.days

dur_summary = closed.groupby("channel").agg(
    closed_rentals=("rental_id", "count"),
    avg_rental_duration_days=("duration_days", "mean"),
)

# --------------------------------------------- 3. combine and compare to SQL
pandas_result = (
    pay_summary.join(dur_summary)
    .reset_index()
    .rename(columns={"channel": "acquisition_channel"})
)
sql_result = pd.read_csv(SQL_OUTPUT)

both = pandas_result.merge(
    sql_result,
    on="acquisition_channel",
    how="outer",
    suffixes=("_pandas", "_sql"),
    indicator=True,
    validate="one_to_one",
)

# Counts must match exactly. The SQL rounds rates/averages to 2 decimals,
# so the unrounded pandas value must be within 0.005 of the SQL value.
checks = {
    "total_payments": 0,
    "successful_payments": 0,
    "payment_success_rate": 0.005,
    "closed_rentals": 0,
    "avg_rental_duration_days": 0.005,
}

all_ok = True
for _, row in both.iterrows():
    print(f"\n{row['acquisition_channel']}")
    if row["_merge"] != "both":
        print("  MISMATCH: channel exists in only one of the two results")
        all_ok = False
        continue
    for column, tolerance in checks.items():
        pandas_value = row[f"{column}_pandas"]
        sql_value = row[f"{column}_sql"]
        ok = abs(pandas_value - sql_value) <= tolerance + 1e-9
        all_ok &= ok
        print(
            f"  {column:<26} pandas={pandas_value:>9.2f}  "
            f"sql={sql_value:>9.2f}  {'OK' if ok else 'MISMATCH'}"
        )

print("\n" + "=" * 60)
print("ALL CHANNELS MATCH" if all_ok else "MISMATCH FOUND - see above")
raise SystemExit(0 if all_ok else 1)
