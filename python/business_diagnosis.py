
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

rentals = pd.read_csv(DATA_DIR / "rentals.csv")
payments = pd.read_csv(DATA_DIR / "payments.csv")

for df in [rentals, payments]:
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )
    df["status"] = df["status"].str.strip().str.lower()

rentals["start_date"] = pd.to_datetime(
    rentals["start_date"]
)

rentals["end_date"] = pd.to_datetime(
    rentals["end_date"]
)

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"]
)

# Latest observed date
cutoff = max(
    rentals["start_date"].max(),
    rentals["end_date"].max(),
    payments["payment_date"].max()
)

months = pd.period_range(
    rentals["start_date"].min(),
    cutoff,
    freq="M"
)

results = []

for month in months:

    month_start = month.start_time
    month_end = min(month.end_time, cutoff)

    new_rentals = rentals[
        (rentals["start_date"] >= month_start)
        & (rentals["start_date"] <= month_end)
    ]

    closed_rentals = rentals[
        (rentals["status"] == "closed")
        & (rentals["end_date"] >= month_start)
        & (rentals["end_date"] <= month_end)
    ]

    active_rentals = rentals[
        (rentals["start_date"] <= month_end)
        & (
            (rentals["status"] == "active")
            | (rentals["end_date"] > month_end)
        )
    ]

    monthly_payments = payments[
        (payments["payment_date"] >= month_start)
        & (payments["payment_date"] <= month_end)
    ]

    successful = monthly_payments[
        monthly_payments["status"] == "success"
    ]

    failed = monthly_payments[
        monthly_payments["status"] == "failed"
    ]

    total_payments = len(monthly_payments)

    success_rate = (
        len(successful) / total_payments * 100
        if total_payments > 0
        else None
    )

    results.append({
        "month": str(month),
        "new_rentals": len(new_rentals),
        "closed_rentals": len(closed_rentals),
        "net_rental_growth": (
            len(new_rentals) - len(closed_rentals)
        ),
        "active_rentals_at_cutoff": len(active_rentals),
        "total_payments": total_payments,
        "successful_payments": len(successful),
        "failed_payments": len(failed),
        "payment_success_rate": (
            round(success_rate, 2)
            if success_rate is not None
            else None
        ),
        "collected_revenue": successful["amount"].sum(),
        "failed_payment_amount": failed["amount"].sum(),
        "partial_month": cutoff < month.end_time.normalize()
    })

diagnosis = pd.DataFrame(results)

diagnosis["revenue_mom_change_pct"] = (
    diagnosis["collected_revenue"]
    .pct_change()
    .mul(100)
    .round(2)
)

print("\n" + "=" * 100)
print("PART C - BUSINESS DIAGNOSIS")
print("=" * 100)

print(diagnosis.to_string(index=False))

print("\nDataset cutoff:", cutoff.date())

output_file = OUTPUT_DIR / "business_diagnosis.csv"

diagnosis.to_csv(output_file, index=False)

print("\nResults saved successfully!")
print("Output:", output_file)
