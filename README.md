# Cityfurnish Analytics Assignment

This project analyzes Cityfurnish rental, payment, and customer acquisition data using SQLite and pandas. It covers monthly business performance, customer cohorts, channel performance, data quality, and a weekly channel-monitoring workflow.

## Objectives

- Measure rentals and successfully collected payment revenue by month.
- Assess three-month customer cohort closure while distinguishing mature and incomplete cohorts.
- Compare acquisition channels by payment success and completed-rental duration.
- Reconcile SQL metrics with an independent pandas calculation.
- Surface data-quality warnings and monitor changes without treating alerts as proof of business deterioration.

## Data

The `data/` directory contains three CSV files:

| File | Main fields |
|---|---|
| `customers.csv` | `customer_id`, `city`, `signup_date`, `channel` |
| `rentals.csv` | `rental_id`, `customer_id`, `product_category`, `start_date`, `end_date`, `monthly_rent`, `status` |
| `payments.csv` | `payment_id`, `rental_id`, `payment_date`, `amount`, `status` |

The supplied snapshot contains 500 customers, 660 rentals, and 2,155 payment records. It is historical data, not a live feed.

## Method

SQLite queries in `sql/` produce the monthly, cohort, and channel analyses. The Python analytics load the CSVs, normalize status values, and independently reproduce or extend those calculations. The channel cross-check compares five metrics for each of five channels: payment totals, successful payments, success rate, closed-rental count, and average valid closed-rental duration.

Payment success is calculated from payment attempts; rental duration is calculated separately from valid closed rentals. Active rentals are excluded because their final duration is not known. Cohort analysis distinguishes customers with a full three-calendar-month observation period from newer, incomplete cohorts.

## Findings in the supplied snapshot

- Meta Ads has the highest payment success rate: 379 of 416 payments (91.11%). It also has the longest average duration among closed rentals: 138.89 days across 81 rentals. These measures do not establish channel profitability.
- Collected revenue decreased from INR 275,840 in June 2026 to INR 182,129 in October, a 33.97% decline. October's rental-start coverage ends on October 12, so the October change may reflect incomplete source coverage.
- On the verification date of 2026-12-06, 332 payments were dated after their rental end date. The report presents these as warnings, not confirmed data errors. The newest payment was dated 2026-11-15, 21 days before that verification date; this exceeds the report's 14-day stale-data warning threshold.
- November is an incomplete reporting period. See [business diagnosis](documentation/business_diagnosis.md) and [data-quality findings](documentation/data_quality_findings.md) for interpretation and limitations.

## Setup

Use Python 3.12 or a compatible version. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The scripts resolve paths from their own locations, but the commands below are shown from the repository root.

## Run the analyses

```powershell
python python/load_data.py
python python/run_sql.py
python python/run_cohort.py
python python/run_channel.py
python python/analysis.py
python python/business_diagnosis.py
python python/cross_check_channels.py
python python/weekly_channel_report.py
```

`load_data.py` creates the local SQLite database. The SQL runners write their results under `outputs/`. Run `run_channel.py` before `cross_check_channels.py`; the latter compares the pandas results with `outputs/channel_analysis.csv`.

The weekly report runs the existing channel SQL against the CSV data using in-memory SQLite. Its exit codes are `0` for no performance alerts, `1` for performance alerts, and `2` for data-quality errors. It writes one channel snapshot per data date to `outputs/channel_history.csv`; `outputs/weekly_alerts.txt` is created only when alerts are raised.

## Automation and notifications

The optional [GitHub Actions workflow](.github/workflows/weekly_channel_report.yml) is scheduled for Mondays at 09:00 India Standard Time and supports manual dispatch. It persists report outputs and uploads artifacts, but it does not refresh the source CSVs. Scheduled monitoring is useful only after an approved process updates `data/*.csv`.

Slack and email notifications are disabled unless their environment variables or GitHub Secrets are configured. Start from [.env.example](.env.example), keep real values out of the repository, and see [weekly monitoring notes](documentation/weekly_channel_monitoring.md). Notification delivery was tested with mocked services; no real messages were sent. GitHub Actions persistence was tested with a local Git simulation, not on a live Actions runner.

The scripts read process environment variables; they do not automatically load a `.env` file.

## Project map

- `sql/` — SQLite analytics queries.
- `python/` — data loading, analysis, channel cross-check, and weekly report.
- `data/` — source CSVs.
- `outputs/` — generated analytical results and weekly history.
- `documentation/` — business findings, data-quality notes, AI disclosure, and verification.
- `Prompt/redacted/` — sanitized prompt/result screenshots; the unredacted source captures are excluded from Git.

For the submission-ready project narrative, see [FINAL_SUBMISSION.md](FINAL_SUBMISSION.md); complete its time and independent no-AI placeholders before submission. For the recorded AI workflow and evidence limitations, see [AI-native working](documentation/ai_native_working.md) and [AI disclosure](documentation/ai_disclosure.md). The root [final.md](final.md) is a historical pre-correction audit; the current verification is in [final verification report](documentation/final_verification_report.md).
