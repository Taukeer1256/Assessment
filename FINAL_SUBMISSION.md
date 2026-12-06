# Cityfurnish Analytics Assignment

## Executive summary

This project uses SQLite and pandas to analyze Cityfurnish rental, payment, and customer acquisition data. It evaluates monthly revenue and rental activity, three-month customer cohorts, acquisition-channel performance, payment data quality, and a weekly monitoring workflow.

The supplied snapshot contains 500 customers, 660 rentals, and 2,155 payment records. SQL and pandas results reconcile. Meta Ads has the highest observed payment success rate and average duration among closed rentals in this snapshot; this does not establish that it is the most profitable channel.

## Part A — SQL analysis and findings

### Monthly rentals and collected revenue

The monthly SQL groups new rentals by start month and collected revenue by successful payment date. The saved results contain 660 rentals and INR 1,989,273 collected revenue across the observed months. Revenue peaked at INR 275,840 in June 2026 and was INR 182,129 in October. November is incomplete.

See [`outputs/monthly_metrics.csv`](outputs/monthly_metrics.csv) and [`sql/analysis.sql`](sql/analysis.sql).

### Three-month customer cohorts

The cohort query distinguishes the full signup cohort from customers who had a complete three-calendar-month observation period by the assumed November 15, 2026 cutoff.

| Signup cohort | Full customers | Mature customers | Qualifying | Closure rate | Observation |
|---|---:|---:|---:|---:|---|
| 2026-01 | 62 | 62 | 9 | 14.52% | Mature |
| 2026-02 | 60 | 60 | 8 | 13.33% | Mature |
| 2026-03 | 47 | 47 | 9 | 19.15% | Mature |
| 2026-04 | 51 | 51 | 4 | 7.84% | Mature |
| 2026-05 | 71 | 71 | 14 | 19.72% | Mature |
| 2026-06 | 52 | 52 | 9 | 17.31% | Mature |
| 2026-07 | 55 | 55 | 12 | 21.82% | Mature |
| 2026-08 | 61 | 27 | 10 | 37.04% of mature customers | Partially observable |
| 2026-09 | 41 | 0 | 0 | Not calculated | Insufficient observation |

The August percentage uses only the 27 mature customers, not all 61 August signups. September is not reported as a complete closure rate.

See [`outputs/cohort_analysis.csv`](outputs/cohort_analysis.csv) and [`sql/cohort_analysis.sql`](sql/cohort_analysis.sql).

### Acquisition channels

Payment success is calculated per payment attempt. Duration is calculated separately for valid closed rentals; active rentals are excluded because their final duration is not known.

| Channel | Payments | Successful | Success rate | Closed rentals | Average duration (days) |
|---|---:|---:|---:|---:|---:|
| Meta Ads | 416 | 379 | 91.11% | 81 | 138.89 |
| Google Ads | 444 | 401 | 90.32% | 89 | 108.88 |
| Partner | 412 | 368 | 89.32% | 74 | 112.70 |
| Organic | 414 | 367 | 88.65% | 80 | 108.00 |
| Referral | 469 | 412 | 87.85% | 99 | 105.76 |

Meta Ads leads on both measures in this sample. These descriptive results alone do not account for acquisition cost, margin, customer mix, or channel incrementality.

See [`outputs/channel_analysis.csv`](outputs/channel_analysis.csv) and [`sql/channel_analysis.sql`](sql/channel_analysis.sql).

## Part B — Python analysis and data quality

The pandas monthly analysis reproduces the SQL monthly results. The separate channel cross-check compares five metrics for each of five channels: 25 comparisons total. In the documented disposable-copy verification, all 25 matched; counts matched exactly and rounded rates/durations were within 0.005.

The existing payment-quality summary reports zero duplicate payment IDs, amount mismatches, and orphan payments in the supplied dataset. The weekly report additionally rejects missing or duplicate customer, rental, and payment primary keys and validates joins before calculating metrics. Test cases for missing/duplicate keys returned exit code 2.

The weekly report's exit codes are:

- `0` — no data-quality failure or performance alert.
- `1` — performance alert or unexpected runtime failure.
- `2` — data-quality failure; metrics are not trusted.

The report identified **332 payments dated after their rental end date**. This is a warning, not a confirmed data error: the supplied files do not establish whether these dates reflect billing/settlement timing or invalid records. On the verification date, December 6, 2026, the latest payment date was November 15, 21 days earlier; that exceeded the 14-day stale-data warning threshold.

See [`outputs/data_quality_summary.csv`](outputs/data_quality_summary.csv), [`python/analysis.py`](python/analysis.py), [`python/cross_check_channels.py`](python/cross_check_channels.py), and [`python/weekly_channel_report.py`](python/weekly_channel_report.py).

## Part C — Business diagnosis and recommendations

The saved business diagnosis shows:

- Collected revenue decreased from INR 275,840 in June to INR 182,129 in October, a 33.97% decrease.
- New rentals fell from 107 in May to 11 in October; October also recorded 87 closures and net rental growth of -76.
- The active rental base declined from 357 in August to 276 in October.
- Payment success declined from 92.99% in July to 84.74% in September. Failed-payment amount in September was INR 39,362; later recovery is unknown.

These are observed trends, not causal findings. October's latest rental start date is October 12, 2026, so incomplete source coverage may contribute to the apparent acquisition decline. November is also incomplete.

Recommended follow-up is to verify source coverage, review closure reasons and contract tenure, examine payment retries and recoveries, and compare channel spend with customer lifetime value and margin before reallocating acquisition budgets.

See [`outputs/business_diagnosis.csv`](outputs/business_diagnosis.csv) and [`documentation/business_diagnosis.md`](documentation/business_diagnosis.md).

## Part D — AI-native workflow, prompts, corrections, and verification

### Prompt and response evidence

The sanitized [`Prompt/redacted/`](Prompt/redacted/) folder contains screenshots of the Claude conversation and later VS Code/Copilot audit. The visible Claude model label is Sonnet 5.5. The following are prompt excerpts visible in those screenshots:

> I’m working on a take-home assignment for an Analytics Intern role at Cityfurnish. I’ve written an SQL query to find which acquisition channel has the highest payment success rate and longest average rental duration. I’ve attached the datasets and my SQL query. Can you check whether my approach is correct? I’m particularly concerned about whether my joins are affecting the calculations and whether I’m handling active rentals correctly. Let me know if I’ve missed anything or made any incorrect assumptions.

> One thing I’m not sure about is whether excluding active rentals makes the average rental duration misleading. Could this affect which channel ranks first? Also, is having the highest payment success rate and longest rental duration enough to say that a channel is performing better overall? What other information would we need?

> Can you independently calculate these metrics using the original CSV files? I want to make sure my SQL results are actually correct rather than just trusting the query output. Also, explain how you’re calculating payment success rate and rental duration so I can understand and verify the logic myself.

> Can you help me write a simple Python script to cross-check my SQL results using pandas? I want to run it locally and compare the results for every acquisition channel. Please use the actual column names from my datasets and make sure the script doesn't change any existing files. Keep the code simple enough for me to understand and explain during an interview.

> Suppose I had to do this analysis every week. How could I automate it instead of manually running the same queries and checking the results? I’d prefer something simple using Python and SQL that checks data quality, updates the metrics and alerts me if a channel’s performance drops significantly.

Claude reviewed the joins and closed-rental treatment, raised censoring and interpretation caveats, and supplied initial versions of the pandas cross-check and weekly report. Its additional exploratory significance/sensitivity figures are not treated as verified results unless reproduced by the maintained analysis. The current cross-check was separately verified in a disposable copy as 25/25 matches.

### Audit and approved corrections

The initial technical audit recorded **10 PASS and 4 FAIL**. The four failures concerned stale alerts after failures, duplicate customer/rental IDs that could multiply joins, missing scheduled-workflow history persistence, and undocumented statistical limitations.

After approval, the scripts added primary-key validation and validated joins; stale alerts are cleared before processing; a Monday 09:00 IST/manual workflow with history persistence was added; and statistical/security documentation was completed. The subsequent verification recorded **13 PASS in temporary-copy or mocked tests, plus one PASS in a local Git persistence simulation**. The simulation is not an actual GitHub Actions run.

Slack and email paths were tested with mocked services only. No live notification was sent. Actual GitHub Actions execution, remote write permissions, artifact upload, and live deployment remain **NOT VERIFIED**.

### Error and attribution boundaries

The uploaded screenshots evidence Claude and Copilot work. An earlier project draft attributed an `acquisition_channel` schema-name debugging episode to ChatGPT, but the separate ChatGPT conversation is not in the supplied screenshot folder. That specific ChatGPT contribution and debugging sequence remain unverified pending owner confirmation or original evidence; they are not presented as established facts here.

The screenshots show the project owner asking Claude to review an SQL query they had written. The owner supplied the task requirements and source data, approved the later hardening, and reports running the weekly report locally with exit code 0, five history rows, and no performance alerts. The latter is owner-reported; the disposable-copy results are documented separately.

See [`documentation/ai_native_working.md`](documentation/ai_native_working.md), [`documentation/ai_disclosure.md`](documentation/ai_disclosure.md), and [`documentation/final_verification_report.md`](documentation/final_verification_report.md). Browser chrome, sidebar chat history, and temporary scratch paths were removed from the copies intended for sharing; unredacted originals are excluded from Git.

## Limitations

- The data is a historical CSV snapshot, not a live feed. The scheduled workflow does not refresh source data.
- Closed-rental duration excludes active rentals and is subject to selection/censoring bias.
- The payment alert uses a two-proportion z-test. Repeated payments may not be independent; minimum sample size does not guarantee suitable expected counts. Multiple channels and repeated weekly testing create false-positive risks. Alerts are investigation signals, not proof of deterioration.
- Marketing spend, margin, payment recovery, cancellation reasons, customer mix, and channel incrementality are unavailable.
- The 332 post-closure-date payments and stale-data warning are not confirmed data errors.
- GitHub Actions execution and live Slack/email delivery have not been verified.
- The independent no-AI response was not located. Its preservation cannot be verified; it is not reconstructed here.

## AI usage disclosure

| Contributor/tool | Contribution and evidence |
|---|---|
| Claude Sonnet 5.5 | Screenshot-backed SQL review, follow-up analysis, pandas cross-check, and initial weekly-report workflow. |
| ChatGPT | An earlier project draft records SQL/debugging assistance, but the specific exchange is not present in the supplied screenshots. This attribution remains unverified. |
| Copilot SDK in VS Code | Later technical audit, approved hardening, and documentation work; audit outcomes are recorded in the verification report. |
| Project owner | Wrote the initial SQL as described in the Claude prompt, provided requirements/source data, approved corrections, and reports local execution. No unsupported completion-time or execution claim is made. |

## Repository structure and execution

| Path | Purpose |
|---|---|
| `data/` | The three source CSV files. |
| `sql/` | Monthly, cohort, and channel SQL queries. |
| `python/` | Data loading, pandas analysis, cross-check, business diagnosis, and weekly report. |
| `outputs/` | Saved analytical results, quality summaries, and channel history. |
| `documentation/` | Business diagnosis, data-quality notes, AI records, monitoring, and verification. |
| `.github/workflows/` | Scheduled/manual weekly report workflow. |
| `Prompt/redacted/` | Sanitized user-provided prompt/result screenshots. |

Install dependencies and run from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python python/load_data.py
python python/run_sql.py
python python/run_cohort.py
python python/run_channel.py
python python/analysis.py
python python/business_diagnosis.py
python python/cross_check_channels.py
python python/weekly_channel_report.py
```

Run `run_channel.py` before `cross_check_channels.py`. The weekly report writes channel history and may return nonzero when data-quality or performance alerts occur. See [`README.md`](README.md) for workflow and notification configuration notes.

## Completion time

**Actual time spent:** `[Enter your truthful completion time here before submission.]`

## Independent no-AI response

**Status:** Not located in the repository; preservation is not verified. Do not replace it with generated text.

`[Paste your original independent no-AI response here, if required by the assessment. Leave this placeholder until you can supply the original.]`
