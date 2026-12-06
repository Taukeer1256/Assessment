# Independent Verification Report (Historical)

> This report records the Part A-C verification snapshot from December 5, 2026, before the follow-on AI-native documentation and automation hardening were complete. Its Part D and submission-readiness statuses are historical. See the [current final verification report](./final_verification_report.md) for the later audit.

## Executive Summary

Parts A, B and C are technically strong and most reported figures reproduce from the original CSV files. A.1, A.3, B.1, B.2 and C have no material numerical discrepancies. A.2 originally used a mature-customer denominator without clearly showing partial observation; the cohort SQL and output have now been corrected to show full, mature and insufficient-observation cohorts.

The strongest points are complete SQLite/Python reconciliation, correct successful-payment revenue handling, robust foreign-key and amount checks, and a focused business diagnosis. The main weaknesses are incomplete cohort transparency, no completed AI disclosure or unchanged no-AI response, no Part D work, and no final submission/time-spent document. The technical implementation is ready for minor documentation corrections; it is not yet final submission-ready.

## Scope and Authority

The authoritative assessment PDF was available and reviewed for all three pages. The original datasets and project implementation were inspected. Independent calculations used `data/customers.csv`, `data/rentals.csv`, and `data/payments.csv`. No existing project file was modified. The independent verification script was run outside the project workspace in a Copilot session file.

## Results Reconciliation

### Dataset and Database

| Metric | Existing/claimed result | Independently calculated result | Difference | Status |
|---|---:|---:|---:|---|
| Customers | 500 (previously observed) | 500 | 0 | PASS |
| Rentals | 660 | 660 | 0 | PASS |
| Active rentals | 237 | 237 | 0 | PASS |
| Closed rentals | 423 | 423 | 0 | PASS |
| Payments | 2,155 | 2,155 | 0 | PASS |
| Successful payments | 1,927 | 1,927 | 0 | PASS |
| Failed payments | 228 | 228 | 0 | PASS |
| Signup range | 2026-01-01 to 2026-09-27 | 2026-01-01 to 2026-09-27 | 0 | PASS |
| Rental start range | 2026-01-03 to 2026-10-12 | 2026-01-03 to 2026-10-12 | 0 | PASS |
| Payment range | 2026-01-04 to 2026-11-15 | 2026-01-04 to 2026-11-15 | 0 | PASS |
| Latest observed date | 2026-11-15 | 2026-11-15 | 0 | PASS |

The SQLite database contains 500 customer rows, 660 rental rows and 2,155 payment rows; each table represents the corresponding CSV accurately. Primary keys are unique, no rental customer or payment rental foreign-key orphan exists in the supplied CSV data, no missing values occur outside rental `end_date`, no invalid end dates exist, and no payment is dated before its rental start.

### A.1 Monthly Rentals and Revenue

| Month | Existing result | Independent result | Difference | Status |
|---|---:|---:|---:|---|
| 2026-01 | 51 rentals / ₹41,457 | 51 / ₹41,457 | 0 / ₹0 | PASS |
| 2026-02 | 77 / ₹103,500 | 77 / ₹103,500 | 0 / ₹0 | PASS |
| 2026-03 | 87 / ₹165,028 | 87 / ₹165,028 | 0 / ₹0 | PASS |
| 2026-04 | 50 / ₹181,018 | 50 / ₹181,018 | 0 / ₹0 | PASS |
| 2026-05 | 107 / ₹254,458 | 107 / ₹254,458 | 0 / ₹0 | PASS |
| 2026-06 | 74 / ₹275,840 | 74 / ₹275,840 | 0 / ₹0 | PASS |
| 2026-07 | 61 / ₹264,048 | 61 / ₹264,048 | 0 / ₹0 | PASS |
| 2026-08 | 71 / ₹242,066 | 71 / ₹242,066 | 0 / ₹0 | PASS |
| 2026-09 | 71 / ₹216,489 | 71 / ₹216,489 | 0 / ₹0 | PASS |
| 2026-10 | 11 / ₹182,129 | 11 / ₹182,129 | 0 / ₹0 | PASS |
| 2026-11 | 0 / ₹63,240 | 0 / ₹63,240 | 0 / ₹0 | PASS |

Totals: 660 rentals and ₹1,989,273 collected revenue. Difference: 0 in both totals.

### A.2 Cohorts

The existing SQL and independent customer-level mature-denominator calculation match exactly:

| Cohort | Existing eligible | Existing qualifying | Existing percentage | Independent mature denominator | Independent qualifying | Independent percentage | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026-01 | 62 | 9 | 14.52% | 62 | 9 | 14.52% | PASS |
| 2026-02 | 60 | 8 | 13.33% | 60 | 8 | 13.33% | PASS |
| 2026-03 | 47 | 9 | 19.15% | 47 | 9 | 19.15% | PASS |
| 2026-04 | 51 | 4 | 7.84% | 51 | 4 | 7.84% | PASS |
| 2026-05 | 71 | 14 | 19.72% | 71 | 14 | 19.72% | PASS |
| 2026-06 | 52 | 9 | 17.31% | 52 | 9 | 17.31% | PASS |
| 2026-07 | 55 | 12 | 21.82% | 55 | 12 | 21.82% | PASS |
| 2026-08 | 27 | 10 | 37.04% | 27 | 10 | 37.04% | PASS |

The full-cohort alternative, with all customers in each signup month, gives August 61 eligible, 18 qualifying, 29.51%. September gives 41 eligible, 6 qualifying, 14.63%. Mature-cohort SQL is more defensible than presenting these immature cohorts as complete percentages. The query should state that the 27 August customers are the only August signups whose three-calendar-month deadline was reached by the November 15 assumed cutoff.

### A.3 Acquisition Channels

| Channel | Existing payments/success/success rate | Independent result | Duration existing/independent | Status |
|---|---:|---:|---:|---|
| Meta Ads | 416 / 379 / 91.11% | 416 / 379 / 91.11% | 138.89 / 138.89 days | PASS |
| Google Ads | 444 / 401 / 90.32% | 444 / 401 / 90.32% | 108.88 / 108.88 days | PASS |
| Partner | 412 / 368 / 89.32% | 412 / 368 / 89.32% | 112.70 / 112.70 days | PASS |
| Organic | 414 / 367 / 88.65% | 414 / 367 / 88.65% | 108.00 / 108.00 days | PASS |
| Referral | 469 / 412 / 87.85% | 469 / 412 / 87.85% | 105.76 / 105.76 days | PASS |

Meta Ads independently ranks first for payment success and longest average closed-rental duration. This supports a performance conclusion, not a profitability conclusion; acquisition cost and retention economics are unavailable.

### B.1 SQL/Python Reconciliation

The pandas reproduction exactly matches the SQL monthly table across all 11 rows. Totals are 660 rentals and ₹1,989,273. The script's tolerance assertion is appropriately exact for this integer/revenue result and does not incorrectly catch and report a failed assertion as success.

### B.2 Payment Data Quality

| Check | Independent affected rows | Distinct IDs | Status |
|---|---:|---:|---|
| Duplicate payment IDs | 0 | 0 | PASS |
| Payment amount mismatches | 0 | — | PASS |
| Orphan payments | 0 | — | PASS |

All three generated anomaly CSV files contain appropriate headers and no data rows. A temporary synthetic test correctly detected 2 duplicated payment rows, 1 amount mismatch and 1 orphan. This confirms the logic would flag known anomalies while the actual dataset remains anomaly-free for these checks.

### C Business Metrics

| Metric | Existing | Independent | Difference | Status |
|---|---:|---:|---:|---|
| June revenue | ₹275,840 | ₹275,840 | ₹0 | PASS |
| October revenue | ₹182,129 | ₹182,129 | ₹0 | PASS |
| June-to-October revenue decline | 33.97% | 33.97% | 0 pp | PASS |
| August active rentals | 357 | 357 | 0 | PASS |
| October active rentals | 276 | 276 | 0 | PASS |
| August-to-October active decline | 22.69% | 22.69% | 0 pp | PASS |
| July payment success | 92.99% | 92.99% | 0 pp | PASS |
| September payment success | 84.74% | 84.74% | 0 pp | PASS |
| July-to-September decline | 8.25 pp | 8.25 pp | 0 pp | PASS |
| September failed payment amount | ₹39,362 | ₹39,362 | ₹0 | PASS |

All monthly business output rows match the independent calculation, including November's `partial_month=true`. Historical active-rental reconstruction is mathematically consistent for the supplied status/end-date rules: rentals started by the month end and either active or ending after the month end are included. Closed end dates and active/null-end-date combinations are internally consistent.

## Assessment Compliance Matrix

| Requirement | Relevant implementation | Supporting evidence | Verification method | Status | Required correction |
|---|---|---|---|---|---|
| A.1 — monthly rentals and successful-payment revenue | `sql/analysis.sql`, `outputs/monthly_metrics.csv` | 11 complete months; 660 rentals; ₹1,989,273 | Independently grouped CSV dates in pandas and executed SQLite SQL | PASS | None |
| A.2 — three-month signup cohort closure | `sql/cohort_analysis.sql`, `outputs/cohort_analysis.csv` | Full/mature August: 61/27; 10 qualifying; 37.04% mature; September: 41 full, insufficient observation | Calendar-month `+3 months` logic and customer-level independent alternative | PASS | Correction applied: explicit full/mature columns and observation status |
| A.3 — acquisition channel success and duration | `sql/channel_analysis.sql`, `outputs/channel_analysis.csv` | Meta Ads 91.11%, 138.89 days; documentation states closed-rental-only treatment and selection-bias limitation | Rejoined customers/rentals/payments independently; calculated duration at rental level | PASS | None |
| B.1 — pandas reproduction and reconciliation | `python/analysis.py`, `outputs/python_monthly_metrics.csv` | Exact match across 11 rows and totals | Independent pandas period aggregation and frame assertions | PASS | None |
| B.2 — duplicate, mismatch and orphan checks | `python/analysis.py`, `outputs/*payments.csv`, `outputs/data_quality_summary.csv` | Three counts are zero; anomaly outputs have headers only | Independent merge/key checks plus temporary synthetic examples | PASS | Clarify null handling and distinct duplicate-ID terminology if submission editing is desired |
| B.3 — production prioritization | `documentation/data_quality_findings.md` | 4 distinct lines, prioritizes duplicate successful payments and explains dashboard impact | Reviewed exact line count and evidence/qualification | PASS | None |
| C — business trend diagnosis | `python/business_diagnosis.py`, `outputs/business_diagnosis.csv`, `documentation/business_diagnosis.md` | Revenue decline, supporting metrics, 3 hypotheses and explicit October source-coverage limitation | Independently reconstructed monthly metrics and checked proposed percentages | PASS | None |
| D — AI-native working | Not implemented | No D output or prompts/corrections/automation section found | Workspace and documentation inspection | NOT STARTED | Complete only after approval |
| Independent no-AI scenario | Outside audit scope | No finding or evaluation performed | PDF requirement identified, implementation excluded | Outside audit scope | Keep original unchanged and separate from later AI work |
| AI disclosure | `documentation/ai_disclosure.md` | File is empty | File inspection | NOT VERIFIED / PENDING | Complete required disclosure and unchanged no-AI response context |
| Final submission document and time spent | Not found | No final document or time declaration found | Workspace inspection | PENDING / UNVERIFIED | Add before actual submission; do not invent time |

## Issues Identified

### Resolved — Cohort observation windows are now transparent

- **Relevant filename:** `sql/cohort_analysis.sql`, `outputs/cohort_analysis.csv`.
- **Resolution:** The query now reports full cohort size, mature cohort size, qualifying customers, closure percentage and observation status.
- **Supporting evidence:** August reports 61 full-cohort customers and 27 mature customers, with 10 qualifying and 37.04%. September reports 41 full-cohort customers with `insufficient_observation`.
- **Verification:** Re-executing `python/run_cohort.py` produced the corrected nine-cohort output.

### Resolved — October source coverage is explicitly caveated in Part C

- **Relevant filename:** `documentation/business_diagnosis.md`.
- **Resolution:** The note now states that the latest rental start is October 12, 2026, that payment and closure records extend to November 15, and that October's acquisition decline may reflect incomplete source coverage.
- **Supporting evidence:** October 11 of 660 rentals start in the month, and no later rental-start date is observed. This can suggest a coverage limitation or weak demand, but it does not establish which occurred.
- **Impact:** Readers are now prevented from interpreting the October decline as a confirmed causal reduction in demand.

### Medium — AI disclosure and submission requirements are incomplete

- **Relevant filename:** `documentation/ai_disclosure.md` is empty.
- **Root cause:** Submission documentation has not been created or populated.
- **Supporting evidence:** The assessment requires the unchanged no-AI scenario, AI tool disclosure and a one-line time declaration. None are implemented in this technical workspace.
- **Impact:** The project is not submission-ready even though Parts A-C are verified.
- **Recommended correction:** Complete the disclosure and submission document only after all analysis work; do not fabricate original work or time spent.

### Low — README is empty

- **Relevant filename:** `README.md`.
- **Root cause:** No project run instructions or overview are present.
- **Supporting evidence:** The file contains no content.
- **Impact:** Reproducibility is less clear for a reviewer even though scripts use relative paths.
- **Recommended correction:** Add brief setup/run commands and expected outputs. This is useful but optional for the assessment requirement.

### Low — Dependency versions are unpinned

- **Relevant filename:** `requirements.txt`.
- **Root cause:** The file lists package names without version pins.
- **Supporting evidence:** No versions are specified.
- **Impact:** Small risk of future behavior differences.
- **Recommended correction:** Optional after core verification; pin versions only if a stable environment or lock file is needed.

## Test Evidence

### Commands and executions

The independent verification used a temporary script stored outside the repository:

That session-local script was not retained in the repository. Its former machine-specific path is intentionally omitted; the evidence and independently computed results are summarized below.

The script loaded the original CSV files with pandas, parsed date columns, checked shapes and missing values, tested keys and relationships, reconstructed all monthly metrics, calculated business metrics and synthetic data-quality cases, and executed each existing SQL file against `cityfurnish.db`.

Existing SQL files successfully executed:

- `sql/analysis.sql`: 11 result rows
- `sql/cohort_analysis.sql`: 8 result rows
- `sql/channel_analysis.sql`: 5 result rows

### Independent calculations

- Full monthly revenue was grouped by successful payment date and compared with start-date rental counts.
- Cohort deadlines were calculated as signup date plus three calendar months.
- Customer eligibility was evaluated separately from full-cohort and mature-customer denominators.
- Channel success rates used payment-attempt records; duration used closed-rental records only.
- Active rentals were reconstructed by month end from start date, status and end date.
- Revenue and active-rental decline percentages were recomputed directly.

### Synthetic data-quality test

A temporary synthetic frame with one duplicated payment ID, one amount mismatch and one orphan rental ID produced:

- 2 affected duplicate-payment rows
- 1 amount mismatch
- 1 orphan payment

These are temporary test evidence only and are not findings in the supplied datasets.

### Limitations

The latest observed payment and rental closure dates are November 15, 2026, making November an incomplete reporting period. Additionally, the latest recorded rental start date is October 12, 2026. Therefore, the sharp decline in October rental acquisitions may partly reflect incomplete source coverage rather than an actual decline in customer demand.

The observed relationships indicate potential contributing factors but do not establish causation. Before making business recommendations, I would verify dataset completeness, marketing expenditure, rental closure reasons, billing schedules and payment recovery information with the relevant teams.

## Evaluation Scorecard

| Area | Score / 10 | Reason |
|---|---:|---|
| SQL correctness | 9.5 | A.1 and A.3 are correct; the cohort query is correct under a mature-customer interpretation but needs clearer reporting. |
| Python correctness | 9.5 | Independent aggregation, joins and reconciliation are accurate and reproducible. |
| Data-quality instincts | 9.0 | All three required checks are implemented, output headers are preserved, and production prioritization is sensible. |
| Business reasoning | 8.5 | The central trend is evidence-based and hypotheses are appropriately qualified, but October coverage should be more explicit. |
| Reproducibility | 8.5 | Relative project paths and SQLite/Pandas scripts work well; the README and dependency pinning could improve setup. |
| Documentation clarity | 7.5 | Business and data-quality notes are clear, but AI disclosure is empty and cohort observation status is insufficiently disclosed. |
| Compliance with Parts A-C | 9.0 | Technical parts are complete and verified, with only cohort wording and one business caveat to improve. |

## Correction Plan

### Must fix before starting Part D

1. **Applied:** The cohort report distinguishes the 27 mature August customers from the full 61-customer August cohort.
2. **Applied:** September is displayed with `insufficient_observation` rather than being silently omitted.
3. **Applied:** The report includes `2026-11-15` as the assumed cutoff and the SQL documents the three-calendar-month deadline interpretation.

### Should improve before final submission

1. **Applied:** The Part C note now includes the October source-coverage caveat.
2. Complete `documentation/ai_disclosure.md` with tool names, prompts, accepted/rejected AI output and self-verification.
3. Preserve the unchanged no-AI scenario separately as required.
4. Add a final submission document and a truthful one-line time-spent declaration.
5. Add a short README with setup and run commands.

### Optional enhancements

1. Pin dependency versions in `requirements.txt`.
2. Add a small automated test module for the three payment-quality rules.
3. Add a cohort maturity count or maturity percentage to the SQL output.
4. Label November as partial and October as source-coverage review in business output documentation.

## Final Verdict

**Parts A, B and C verified — ready to proceed to Part D.**

The core SQL, pandas and business calculations are verified and internally consistent. The cohort correction requested before Part D has been applied. Part D remains unstarted.
