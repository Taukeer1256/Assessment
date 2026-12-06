"""
Weekly channel report: data-quality checks -> metrics -> history -> alerts.

Run weekly with: python python/weekly_channel_report.py
Exit codes: 0 = no performance alerts, 1 = performance alert(s),
            2 = data-quality errors (metrics not trusted).

Reads data/*.csv and sql/channel_analysis.sql. Writes
outputs/channel_history.csv and, when there are alerts,
outputs/weekly_alerts.txt.

Optional notifications use SLACK_WEBHOOK_URL, or ALERT_EMAIL_TO with
SMTP_USER and SMTP_PASSWORD. SMTP_HOST and SMTP_PORT default to Gmail
STARTTLS settings. Set NOTIFY_ON_SUCCESS=1 to send success messages.
"""
import http.client
import json
import math
import os
import smtplib
import sqlite3
import sys
import urllib.error
import urllib.request
from email.message import EmailMessage
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SQL_FILE = BASE_DIR / "sql" / "channel_analysis.sql"
HISTORY_FILE = BASE_DIR / "outputs" / "channel_history.csv"
ALERTS_FILE = BASE_DIR / "outputs" / "weekly_alerts.txt"

# Alert settings
RECENT_DAYS = 28
BASELINE_DAYS = 84
MIN_PAYMENTS = 20
SUCCESS_DROP_POINTS = 5.0
P_VALUE_LIMIT = 0.05
DURATION_DROP_DAYS = 10.0
STALE_DAYS = 14


def notify(subject, body):
    """Send configured notifications without hiding report results on failure."""
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")
    recipient = os.environ.get("ALERT_EMAIL_TO")
    if not webhook_url and not recipient:
        print(
            "(Notifications disabled: set SLACK_WEBHOOK_URL and/or "
            "ALERT_EMAIL_TO to enable.)"
        )
        return

    if webhook_url:
        try:
            request = urllib.request.Request(
                webhook_url,
                data=json.dumps({"text": f"*{subject}*\n{body}"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(request, timeout=15):
                pass
        except (
            http.client.HTTPException,
            urllib.error.URLError,
            OSError,
            TypeError,
            ValueError,
        ) as error:
            print(f"(Slack notification failed: {type(error).__name__})")

    if recipient:
        missing = [
            name
            for name in ("SMTP_USER", "SMTP_PASSWORD")
            if not os.environ.get(name)
        ]
        if missing:
            print(
                "(Email notification failed: set "
                + ", ".join(missing)
                + " when ALERT_EMAIL_TO is configured.)"
            )
            return

        try:
            message = EmailMessage()
            message["Subject"] = subject
            message["From"] = os.environ["SMTP_USER"]
            message["To"] = recipient
            message.set_content(body)
            with smtplib.SMTP(
                os.environ.get("SMTP_HOST") or "smtp.gmail.com",
                int(os.environ.get("SMTP_PORT") or "587"),
                timeout=15,
            ) as server:
                server.starttls()
                server.login(
                    os.environ["SMTP_USER"],
                    os.environ["SMTP_PASSWORD"],
                )
                server.send_message(message)
        except (smtplib.SMTPException, OSError, TypeError, ValueError) as error:
            print(f"(Email notification failed: {type(error).__name__})")


def notify_on_crash(exc_type, exc_value, exc_traceback):
    """Notify on unexpected exceptions and retain normal traceback handling."""
    notify("Channel report CRASHED", f"{exc_type.__name__}: {exc_value}")
    sys.__excepthook__(exc_type, exc_value, exc_traceback)


sys.excepthook = notify_on_crash


def clear_stale_alert_file():
    try:
        ALERTS_FILE.unlink()
    except FileNotFoundError:
        pass


clear_stale_alert_file()

customers = pd.read_csv(DATA_DIR / "customers.csv")
rentals = pd.read_csv(
    DATA_DIR / "rentals.csv",
    parse_dates=["start_date", "end_date"],
)
payments = pd.read_csv(DATA_DIR / "payments.csv", parse_dates=["payment_date"])
payments["status"] = payments["status"].str.strip().str.lower()

errors, warnings = [], []

primary_keys = (
    ("customers", customers, "customer_id"),
    ("rentals", rentals, "rental_id"),
    ("payments", payments, "payment_id"),
)
for table_name, frame, key in primary_keys:
    if key not in frame.columns:
        errors.append(f"missing primary-key column {key} in {table_name}")

if errors:
    print("DATA QUALITY: ERRORS FOUND")
    for error in errors:
        print("  ERROR:", error)
    notify(
        "Channel report: DATA QUALITY ERROR (no metrics produced)",
        "\n".join(f" - {error}" for error in errors),
    )
    raise SystemExit(2)

for table_name, frame, key in primary_keys:
    missing_keys = int(frame[key].isna().sum())
    if missing_keys:
        errors.append(
            f"{missing_keys} missing {key} value(s) in {table_name}"
        )
    duplicate_keys = int(frame[key].duplicated().sum())
    if duplicate_keys:
        errors.append(
            f"{duplicate_keys} duplicate {key} value(s) in {table_name}"
        )

if errors:
    print("DATA QUALITY: ERRORS FOUND")
    for error in errors:
        print("  ERROR:", error)
    notify(
        "Channel report: DATA QUALITY ERROR (no metrics produced)",
        "\n".join(f" - {error}" for error in errors),
    )
    raise SystemExit(2)

as_of = None
if payments.empty:
    errors.append("no payments found")
else:
    as_of = payments["payment_date"].max()
    if pd.isna(as_of):
        errors.append("no valid payment dates found")
        as_of = None

orphan_rentals = (~payments["rental_id"].isin(rentals["rental_id"])).sum()
if orphan_rentals:
    errors.append(
        f"{orphan_rentals} payment(s) point to a rental_id that does not exist"
    )

orphan_customers = (~rentals["customer_id"].isin(customers["customer_id"])).sum()
if orphan_customers:
    errors.append(
        f"{orphan_customers} rental(s) point to a customer_id that does not exist"
    )

bad_status = (~payments["status"].isin(["success", "failed"])).sum()
if bad_status:
    errors.append(
        f"{bad_status} payment(s) with a status other than success/failed"
    )

nulls = payments[
    ["payment_id", "rental_id", "payment_date", "amount", "status"]
].isna().sum().sum()
if nulls:
    errors.append(f"{nulls} missing value(s) in payments")

if not payments.empty:
    joined = payments.merge(
        rentals,
        on="rental_id",
        how="inner",
        validate="many_to_one",
    )
    amount_mismatches = (joined["amount"] != joined["monthly_rent"]).sum()
    if amount_mismatches:
        warnings.append(
            f"{amount_mismatches} payment(s) whose amount differs from "
            "the rental's monthly_rent"
        )

    late_payments = (
        joined["end_date"].notna()
        & (joined["payment_date"] > joined["end_date"])
    ).sum()
    if late_payments:
        warnings.append(
            f"{late_payments} payment(s) dated after their rental's end_date"
        )

if as_of is not None:
    age = (pd.Timestamp.today().normalize() - as_of).days
    if age > STALE_DAYS:
        warnings.append(
            f"newest payment is {age} days old - is the data feed stale?"
        )

print(f"Data as of {as_of.date() if as_of is not None else 'unknown'}")
print("DATA QUALITY:", "ERRORS FOUND" if errors else "no errors")
for error in errors:
    print("  ERROR:", error)
for warning in warnings:
    print("  warn :", warning)
if errors:
    print("\nStopping: metrics would not be trustworthy until the errors above are fixed.")
    data_date = as_of.date() if as_of is not None else "unknown"
    notify(
        "Channel report: DATA QUALITY ERROR (no metrics produced)",
        f"Data as of {data_date}\n" + "\n".join(f" - {error}" for error in errors),
    )
    raise SystemExit(2)

assert as_of is not None

# Metrics: load the CSVs into a fresh in-memory SQLite database and run the SQL.
connection = sqlite3.connect(":memory:")
try:
    customers.to_sql("customers", connection, index=False)
    rentals.assign(
        start_date=rentals["start_date"].dt.strftime("%Y-%m-%d"),
        end_date=rentals["end_date"].dt.strftime("%Y-%m-%d"),
    ).to_sql("rentals", connection, index=False)
    payments.assign(
        payment_date=payments["payment_date"].dt.strftime("%Y-%m-%d")
    ).to_sql("payments", connection, index=False)
    metrics = pd.read_sql_query(
        SQL_FILE.read_text(encoding="utf-8"),
        connection,
    )
finally:
    connection.close()

metrics.insert(0, "run_date", as_of.strftime("%Y-%m-%d"))

# Keep only one snapshot per channel for each run date.
HISTORY_FILE.parent.mkdir(exist_ok=True)
if HISTORY_FILE.exists():
    history = pd.read_csv(HISTORY_FILE)
else:
    history = pd.DataFrame(columns=metrics.columns)

run_date = metrics["run_date"].iloc[0]
previous = history[history["run_date"] < run_date]
history = pd.concat(
    [history[history["run_date"] != run_date], metrics],
    ignore_index=True,
)
history.to_csv(HISTORY_FILE, index=False)


def two_proportion_p_value(x1, n1, x2, n2):
    """Return a two-sided pooled z-test p-value for two proportions."""
    pooled = (x1 + x2) / (n1 + n2)
    standard_error = math.sqrt(
        pooled * (1 - pooled) * (1 / n1 + 1 / n2)
    )
    if standard_error == 0:
        return 1.0
    z_score = (x1 / n1 - x2 / n2) / standard_error
    return math.erfc(abs(z_score) / math.sqrt(2))


pay = (
    payments
    .merge(
        rentals[["rental_id", "customer_id"]],
        on="rental_id",
        validate="many_to_one",
    )
    .merge(
        customers[["customer_id", "channel"]],
        on="customer_id",
        validate="many_to_one",
    )
)
pay["ok"] = pay["status"] == "success"
recent_start = as_of - pd.Timedelta(days=RECENT_DAYS)
baseline_start = recent_start - pd.Timedelta(days=BASELINE_DAYS)
recent = pay[pay["payment_date"] > recent_start]
baseline = pay[
    (pay["payment_date"] > baseline_start)
    & (pay["payment_date"] <= recent_start)
]

alerts, rows = [], []
for channel in sorted(pay["channel"].unique()):
    recent_payments = recent[recent["channel"] == channel]
    baseline_payments = baseline[baseline["channel"] == channel]
    recent_rate = (
        100 * recent_payments["ok"].mean()
        if len(recent_payments)
        else float("nan")
    )
    baseline_rate = (
        100 * baseline_payments["ok"].mean()
        if len(baseline_payments)
        else float("nan")
    )
    note = ""
    if (
        len(recent_payments) < MIN_PAYMENTS
        or len(baseline_payments) < MIN_PAYMENTS
    ):
        note = "too few payments to judge"
    else:
        p_value = two_proportion_p_value(
            recent_payments["ok"].sum(),
            len(recent_payments),
            baseline_payments["ok"].sum(),
            len(baseline_payments),
        )
        if (
            baseline_rate - recent_rate >= SUCCESS_DROP_POINTS
            and p_value < P_VALUE_LIMIT
        ):
            note = f"ALERT (p={p_value:.3f})"
            alerts.append(
                f"{channel}: payment success fell from {baseline_rate:.1f}% "
                f"to {recent_rate:.1f}% (last {RECENT_DAYS}d, "
                f"n={len(recent_payments)} vs prior {BASELINE_DAYS}d, "
                f"n={len(baseline_payments)}; p={p_value:.3f})"
            )
    rows.append(
        (
            channel,
            len(recent_payments),
            recent_rate,
            len(baseline_payments),
            baseline_rate,
            note,
        )
    )

print(f"\nPAYMENT SUCCESS: last {RECENT_DAYS} days vs prior {BASELINE_DAYS} days")
print(f"{'channel':<12}{'n_now':>6}{'rate_now':>10}{'n_base':>8}{'rate_base':>10}  note")
for channel, n_recent, rate_recent, n_baseline, rate_baseline, note in rows:
    print(
        f"{channel:<12}{n_recent:>6}{rate_recent:>9.1f}%"
        f"{n_baseline:>8}{rate_baseline:>9.1f}%  {note}"
    )

if not previous.empty:
    last_run = previous["run_date"].max()
    last_metrics = previous[previous["run_date"] == last_run].set_index(
        "acquisition_channel"
    )["avg_rental_duration_days"]
    for _, row in metrics.iterrows():
        previous_duration = last_metrics.get(row["acquisition_channel"])
        if (
            pd.notna(previous_duration)
            and pd.notna(row["avg_rental_duration_days"])
            and previous_duration - row["avg_rental_duration_days"]
            >= DURATION_DROP_DAYS
        ):
            alerts.append(
                f"{row['acquisition_channel']}: avg closed-rental duration "
                f"fell from {previous_duration:.1f} to "
                f"{row['avg_rental_duration_days']:.1f} days since the "
                f"{last_run} run"
            )

print("\nLATEST METRICS (from sql/channel_analysis.sql)")
print(metrics.drop(columns="run_date").to_string(index=False))

if alerts:
    alert_text = (
        f"Channel alerts for data as of {as_of.date()}:\n"
        + "\n".join(f" - {alert}" for alert in alerts)
    )
    ALERTS_FILE.write_text(alert_text + "\n", encoding="utf-8")
    print("\n" + alert_text)
    notify(f"Channel report ALERT ({len(alerts)})", alert_text)
    raise SystemExit(1)

if ALERTS_FILE.exists():
    ALERTS_FILE.unlink()
print("\nNo alerts.")
if os.environ.get("NOTIFY_ON_SUCCESS") == "1":
    notify(
        "Channel report OK",
        f"Ran for data as of {as_of.date()}. No data-quality errors, no alerts.",
    )
elif not os.environ.get("SLACK_WEBHOOK_URL") and not os.environ.get(
    "ALERT_EMAIL_TO"
):
    print(
        "(Notifications disabled: set SLACK_WEBHOOK_URL and/or "
        "ALERT_EMAIL_TO to enable.)"
    )
