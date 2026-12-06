
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

# Load original datasets
customers = pd.read_csv(DATA_DIR / "customers.csv")
rentals = pd.read_csv(DATA_DIR / "rentals.csv")
payments = pd.read_csv(DATA_DIR / "payments.csv")

# Standardize column names
for df in [customers, rentals, payments]:
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

# Convert date columns
customers["signup_date"] = pd.to_datetime(
    customers["signup_date"]
)

rentals["start_date"] = pd.to_datetime(
    rentals["start_date"]
)

rentals["end_date"] = pd.to_datetime(
    rentals["end_date"]
)

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"]
)

# Normalize payment status
payments["status"] = (
    payments["status"]
    .str.strip()
    .str.lower()
)

# ==========================================
# PART B.1: Reproduce SQL results
# ==========================================

print("\n" + "=" * 70)
print("PART B.1 - MONTHLY METRICS")
print("=" * 70)

rentals["month"] = (
    rentals["start_date"]
    .dt.to_period("M")
)

payments["month"] = (
    payments["payment_date"]
    .dt.to_period("M")
)

monthly_rentals = (
    rentals.groupby("month")
    .size()
    .rename("new_rentals")
)

monthly_revenue = (
    payments.loc[payments["status"] == "success"]
    .groupby("month")["amount"]
    .sum()
    .rename("collected_revenue")
)

# Complete calendar range
first_month = min(
    rentals["month"].min(),
    payments["month"].min()
)

last_month = max(
    rentals["month"].max(),
    payments["month"].max()
)

months = pd.period_range(
    first_month,
    last_month,
    freq="M"
)

monthly_metrics = pd.concat(
    [monthly_rentals, monthly_revenue],
    axis=1
)

monthly_metrics = (
    monthly_metrics
    .reindex(months)
    .fillna(0)
)

monthly_metrics.index.name = "month"

monthly_metrics = monthly_metrics.reset_index()

monthly_metrics["month"] = (
    monthly_metrics["month"].astype(str)
)

monthly_metrics["new_rentals"] = (
    monthly_metrics["new_rentals"].astype(int)
)

print(monthly_metrics.to_string(index=False))

monthly_metrics.to_csv(
    OUTPUT_DIR / "python_monthly_metrics.csv",
    index=False
)

# Compare Python and SQL results
sql_results = pd.read_csv(
    OUTPUT_DIR / "monthly_metrics.csv"
)

sql_results = (
    sql_results.sort_values("month")
    .reset_index(drop=True)
)

python_results = (
    monthly_metrics.sort_values("month")
    .reset_index(drop=True)
)

print("\nSQL vs Python Verification:")

pd.testing.assert_frame_equal(
    sql_results,
    python_results,
    check_dtype=False,
    check_exact=False,
    rtol=0,
    atol=0.000001
)

print("PASS: SQL and Python results match.")

# ==========================================
# PART B.2: DATA QUALITY CHECKS
# ==========================================

print("\n" + "=" * 70)
print("PART B.2 - DATA QUALITY CHECKS")
print("=" * 70)

# Check 1: Duplicate payment IDs
duplicate_payments = payments[
    payments["payment_id"].duplicated(keep=False)
].copy()

duplicate_id_count = (
    duplicate_payments["payment_id"].nunique()
)

print("\n1. DUPLICATE PAYMENT IDs")
print("-" * 50)

print(
    "Affected rows:",
    len(duplicate_payments)
)

print(
    "Distinct duplicated IDs:",
    duplicate_id_count
)

print(
    duplicate_payments.head(10)
    .to_string(index=False)
)

duplicate_payments.to_csv(
    OUTPUT_DIR / "duplicate_payments.csv",
    index=False
)

# Check 2: Payment amount mismatches

payment_rental = payments.merge(
    rentals[["rental_id", "monthly_rent"]],
    on="rental_id",
    how="left",
    indicator=True,
    validate="many_to_one"
)

amount_mismatches = payment_rental[
    (payment_rental["_merge"] == "both")
    & payment_rental["amount"].notna()
    & payment_rental["monthly_rent"].notna()
    & (
        (
            payment_rental["amount"]
            - payment_rental["monthly_rent"]
        ).abs() > 0.000001
    )
].copy()

amount_mismatches["amount_difference"] = (
    amount_mismatches["amount"]
    - amount_mismatches["monthly_rent"]
)

print("\n2. PAYMENT AMOUNT MISMATCHES")
print("-" * 50)

print(
    "Affected rows:",
    len(amount_mismatches)
)

print(
    amount_mismatches.head(10)
    .to_string(index=False)
)

amount_mismatches.to_csv(
    OUTPUT_DIR / "amount_mismatches.csv",
    index=False
)

# Check 3: Orphan payments
orphan_payments = payment_rental[
    payment_rental["_merge"] == "left_only"
].copy()

print("\n3. ORPHAN PAYMENTS")
print("-" * 50)

print(
    "Affected rows:",
    len(orphan_payments)
)

print(
    orphan_payments.head(10)
    .to_string(index=False)
)

orphan_payments.to_csv(
    OUTPUT_DIR / "orphan_payments.csv",
    index=False
)

# ==========================================
# DATA QUALITY SUMMARY
# ==========================================

summary = pd.DataFrame({
    "issue": [
        "Duplicate payment IDs",
        "Payment amount mismatches",
        "Orphan payments"
    ],
    "affected_rows": [
        len(duplicate_payments),
        len(amount_mismatches),
        len(orphan_payments)
    ]
})

summary["percentage_of_payment_rows"] = (
    summary["affected_rows"]
    / len(payments)
    * 100
).round(2)

print("\n" + "=" * 70)
print("DATA QUALITY SUMMARY")
print("=" * 70)

print(summary.to_string(index=False))

summary.to_csv(
    OUTPUT_DIR / "data_quality_summary.csv",
    index=False
)

print("\nAnalysis completed successfully!")
print(f"Results saved in: {OUTPUT_DIR}")
