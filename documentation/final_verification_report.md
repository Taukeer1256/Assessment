# Final Verification Report

## Scope and safeguards

This report records the approved hardening of the weekly channel automation and the subsequent documentation review. Test mutations were made only in temporary project copies under the system temporary directory. The original CSVs, SQL, and existing analytical scripts were not edited. No separate independent no-AI response was located, so its preservation cannot be verified; no file identified as that response was edited. The AI-native, disclosure, and final-submission documents were intentionally updated or prepared. Slack and email transports were mocked; no real messages were sent. No changes were committed or pushed.

The [AI-native working record](./ai_native_working.md) and [AI disclosure](./ai_disclosure.md) were updated to reflect the supplied prompt/result screenshots. The independent no-AI response was not located; this report does not claim that it was preserved.

## Before-and-after audit

The “before” column reflects the approved pre-change audit recorded in the root [final.md](../final.md). The “after” status describes the temporary-copy tests and configuration review performed for this change.

| # | Check | Before | After | Evidence |
|---|---|---|---|---|
| 1 | SQL and pandas channel metrics agree within documented rounding tolerance | PASS | **PASS** | Re-ran [run_channel.py](../python/run_channel.py) and [cross_check_channels.py](../python/cross_check_channels.py) in a temporary copy. All five channels matched; counts matched exactly and rounded rate/duration values were within 0.005. |
| 2 | Data-quality failures return exit code 2 | PASS | **PASS** | Duplicate and missing `customer_id`, `rental_id`, and `payment_id` values, plus missing primary-key columns, each stopped the weekly report with exit 2. |
| 3 | Performance alerts return exit code 1 | PASS | **PASS** | A simulated recent payment-success collapse and a seeded closed-duration regression each produced an alert and exit 1. |
| 4 | Successful report returns exit code 0 | PASS | **PASS** | The unmodified sample-data report completed with exit 0. |
| 5 | Repeated same-date runs do not duplicate history | PASS | **PASS** | Two successful runs left five channel rows for one run date. |
| 6 | Stale alert files cannot mislead after failure | FAIL | **PASS** | A prior alert file was removed before both a data-quality exit 2 and a simulated unexpected SQL exception (exit 1). The ordinary no-alert success path also left no stale alert file. |
| 7 | Slack and email notifications work with mocked services | PASS | **PASS** | Mocked Slack and SMTP recorded successful messages for success, data-quality, performance-alert, and crash paths. Empty SMTP host/port values selected the Gmail STARTTLS defaults. |
| 8 | Notification failures preserve report exit codes | PASS | **PASS** | Mocked Slack/SMTP failures preserved success exit 0, data-quality exit 2, alert exit 1, and crash exit 1. |
| 9 | No credentials or real webhook/token values are present | PASS (qualified) | **PASS** | A scan of project text found zero high-confidence webhook, token, private-key, AWS-key, or static credential-assignment patterns. `.env.example` contains only blank placeholders and `NOTIFY_ON_SUCCESS=0`; `.env.example` is not ignored. |
| 10 | Duplicate customer/rental IDs cannot inflate report metrics | FAIL | **PASS** | Duplicate customer and rental keys were rejected with exit 2 before joins or SQL execution. `validate="many_to_one"` also guards the pandas joins. |
| 11 | Unexpected exceptions are handled correctly | PASS | **PASS** | Invalid SQL caused the stale alert to be removed, emitted the standard traceback, attempted mocked crash notifications, and exited nonzero (1); notification failures did not hide the exception. |
| 12 | Scheduled workflow preserves history across executions | FAIL | **PASS (local simulation); NOT VERIFIED on GitHub Actions** | YAML validation confirmed Monday 03:30 UTC (09:00 IST), manual dispatch, serialized runs, output persistence, and always-run artifact upload. A local bare-Git simulation persisted five rows after run 1; a refreshed-data run exited 1, persisted its alert and a second date, and a fresh checkout read ten rows across two dates. No actual GitHub Actions run or artifact upload was performed. |
| 13 | Statistical assumptions and limitations are documented | FAIL | **PASS** | [weekly_channel_monitoring.md](./weekly_channel_monitoring.md) documents independence assumptions and repeated-payment dependence, expected-count/normal-approximation requirements, small samples, multiple/repeated testing, duration selection bias, and the investigative—not conclusive—nature of alerts. |
| 14 | Existing SQL/Python analytics remain unchanged and correct | PASS | **PASS** | The existing monthly SQL, cohort SQL, channel SQL, pandas monthly analysis, and business-diagnosis scripts ran in a temporary copy. Their five saved result files matched the workspace outputs. The original data, SQL, and analytical scripts remain unchanged; AI-native/disclosure documentation was intentionally updated. The independent no-AI response was not located, so its preservation is not verified. |

## Changes made

- Updated [weekly_channel_report.py](../python/weekly_channel_report.py) to reject missing/duplicate primary keys before joins, retain many-to-one merge validation, and remove stale alert files at startup. Empty payment input now follows the data-quality exit path rather than referencing an unset date.
- Updated [cross_check_channels.py](../python/cross_check_channels.py) to reject invalid primary keys/orphan references and validate many-to-one/one-to-one joins.
- Updated [.gitignore](../.gitignore) for `.env`, `.env.*`, `__pycache__/`, `*.pyc`, Windows `desktop.ini`, and unredacted prompt screenshots, while allowing `.env.example` and sanitized evidence.
- Added [.env.example](../.env.example) with placeholders only.
- Added [weekly_channel_report.yml](../.github/workflows/weekly_channel_report.yml) for Monday 09:00 IST and manual dispatch, with per-ref concurrency, dependency installation, Git-backed output persistence, nonzero-status propagation, and always-run artifact upload.
- Added [weekly_channel_monitoring.md](./weekly_channel_monitoring.md) with statistical and operational limitations.
- Added this verification report.
- Updated [README.md](../README.md), [ai_native_working.md](./ai_native_working.md), and [ai_disclosure.md](./ai_disclosure.md) with project instructions, evidence-bounded AI attribution, and the current results.
- Added [FINAL_SUBMISSION.md](../FINAL_SUBMISSION.md) as a consolidated, PDF-ready draft with placeholders for owner-supplied items.
- Labeled [verification_report.md](./verification_report.md) as historical and removed its machine-specific session path. Labeled [final.md](../final.md) as the pre-correction audit and [last_two_prompts_and_results.md](../last_two_prompts_and_results.md) as a prompt/result summary rather than a verbatim transcript.

No original dataset, SQL query, or existing monthly/cohort/business analytics script was edited. The AI-native and disclosure documents were intentionally updated. The independent no-AI response was not located; no claim is made that it was preserved.

## Commands and test evidence

Commands were run against temporary project copies using the workspace Python 3.12.6 environment. The test driver was executed through PowerShell as an inline Python script (`@' ... '@ | & .\.venv\Scripts\python.exe -`); it created and later removed temporary test projects.

Existing analytics regenerated and compared in the temporary copy:

```text
python python/load_data.py
python python/run_sql.py
python python/run_cohort.py
python python/run_channel.py
python python/analysis.py
python python/business_diagnosis.py
```

The regenerated `monthly_metrics.csv`, `cohort_analysis.csv`, `channel_analysis.csv`, `python_monthly_metrics.csv`, and `business_diagnosis.csv` matched their workspace counterparts (pandas frame comparison, absolute tolerance `1e-8`).

Focused automation outcomes:

```text
cross_check_channels.py                         exit 0; all five channels matched
weekly_channel_report.py (sample data)          exit 0
weekly_channel_report.py (same-date rerun)      exit 0; five history rows, no duplicate run date
weekly_channel_report.py (duplicate/missing PK) exit 2
weekly_channel_report.py (payment collapse)     exit 1; alert file written
weekly_channel_report.py (duration regression)  exit 1
weekly_channel_report.py (unexpected SQL error) exit 1; traceback retained
```

The primary-key suite covered duplicate, missing-value, and missing-column cases for all three ID columns. Duplicate customer/rental cases exited before any metric-producing join. The cross-check independently rejected duplicate customer/rental keys and missing payment IDs with exit 2.

Mocked Slack/SMTP tests recorded successful sends on the success, alert, data-quality, and crash paths. A second set configured both mocked transports to fail; the observed report exit codes remained `0`, `1`, or `2` as expected. Test-only webhook addresses used the reserved `.invalid` domain, and the patched `urlopen`/SMTP implementations prevented network access.

Workflow configuration was parsed with PyYAML 6.0.4. A timezone check confirmed `03:30 UTC` is `09:00` in `Asia/Kolkata`. `git check-ignore` confirmed `.env` and Python cache paths are ignored while `.env.example` is allowed.

Local persistence simulation (not a GitHub Actions execution):

```text
local job 1: report exit 0; committed five channel history rows
local job 2: simulated refreshed input; report exit 1; committed alert and second snapshot
fresh local checkout: ten history rows across two dates; alert and simulated log present
```

Python syntax checks reported no syntax errors for either changed script. Pylance diagnostics for both scripts were empty. A credential-pattern scan reported zero high-confidence matches. The source data, SQL, and existing analytical scripts remained unchanged; the AI-native and disclosure documents were intentionally updated.

## Remaining limitations

- GitHub Actions itself, the remote branch write permission, branch-protection interaction, and GitHub artifact service were not exercised. Repository Actions permissions and `contents: write` must permit the workflow to push output history.
- The workflow does not refresh `data/*.csv`. A scheduled run only monitors new data if an approved ingestion process updates the source files before the schedule; otherwise the same data date is replaced idempotently.
- No live Slack or email delivery was tested. Configure secrets only when intentionally enabling delivery.
- The configured 20-payment minimum does not ensure the z-test's expected-success/expected-failure counts are adequate. The script does not implement a small-sample exact test, cluster repeated customer/rental payments, or adjust for multiple channels and repeated weekly monitoring.
- Closed-rental duration excludes active rentals and is subject to selection/censoring bias. Alerts are investigation signals, not proof of deterioration.

## Final status

**13 checks PASS in temporary-copy or mocked tests, plus one PASS in a local Git persistence simulation.** GitHub Actions execution and live Slack/email delivery remain **NOT VERIFIED**. No FAIL remains in the tested local behavior. The original datasets, analytical SQL, and results remain unchanged; AI-native and disclosure documents were updated. The independent no-AI response was not located, so its preservation cannot be verified. No commit, push, live notification, or actual workflow dispatch was performed.

## Documentation review and submission readiness

### Current local-copy verification

On 2026-12-06, a disposable copy of the project was run with notifications disabled:

```text
cross_check_channels.py: exit 0; 25/25 metric comparisons OK
weekly_channel_report.py: exit 0; five history rows; no performance alert file
Data as of 2026-11-15
DATA QUALITY: no errors
warn: newest payment is 21 days old - is the data feed stale?
No alerts.
```

An independent pandas calculation counted **332 payments dated after their rental end date**. They are emitted as a warning, not a confirmed error: the supplied data does not establish whether they are invalid payments or legitimate post-closure billing/settlement. The stale-data warning is also a warning, not an integrity failure; on 2026-12-06 the newest payment was 21 days old, exceeding the configured 14-day threshold. The report's successful exit code and no-alert result are consistent with those warnings.

The owner separately reports an original-workspace run with exit code 0, five history rows, and no performance alerts. The current [channel_history.csv](../outputs/channel_history.csv) contains five channel snapshots. The owner-reported process exit is distinguished from the disposable-copy execution above.

### Markdown, privacy, and link review

The eleven project Markdown files were checked as UTF-8; no decoding errors, broken local links, email-like strings, or repeated long paragraphs were found. The machine-specific session path in the historical verification report was removed. The root audit and prompt-summary files are explicitly labeled historical/summary records to distinguish them from current status and verbatim transcripts; remaining repeated findings are intentional cross-references between the audit, README, and Part D record.

The source CSV schemas contain customer/rental IDs, city, dates, and channel/product/payment fields; no name, phone, or email fields were found. IDs and city remain data and should only be included if permitted by the assignment. `.env.example` contains placeholders only, and the project text scan found no high-confidence credential or real webhook patterns. The 36 PNGs in [Prompt/redacted/](../Prompt/redacted/) were visually reviewed after sanitization. Browser chrome, sidebar chat history, and the visible temporary scratch path were removed from the copies. The unredacted source captures and Windows `desktop.ini` are ignored; `.venv/` remains ignored and should not be committed.

### Untracked-file recommendations

Recommended for the repository:

- `python/cross_check_channels.py` and `python/weekly_channel_report.py` — requested automation.
- `.github/workflows/weekly_channel_report.yml`, `.env.example`, and the `.gitignore` update — workflow and safe configuration template.
- `documentation/ai_native_working.md`, `documentation/ai_disclosure.md`, `documentation/weekly_channel_monitoring.md`, and this report.
- `outputs/channel_history.csv` — the current five-row aggregate snapshot needed to carry existing history into the first workflow run.
- `README.md` — setup, scope, findings, and commands.
- `FINAL_SUBMISSION.md` — consolidated submission draft; complete its two owner-supplied placeholders before use.
- `Prompt/redacted/*.png` — sanitized evidence of the Claude prompts/results and Copilot audit. The unredacted source captures and `Prompt/desktop.ini` are ignored and should not be committed.

The root `final.md` and `last_two_prompts_and_results.md` may be included as supporting process history because they preserve the initial audit result and summarized prompt/results. They are not verbatim records of every prompt; the root audit is explicitly pre-correction. Keep them only if that history is useful to the reviewer. Do not include `.venv/`, temporary test copies/logs, or machine-specific session paths.

### Remaining assessment requirements

- The uploaded screenshots now provide evidence of Claude Sonnet 5.5 prompts and responses, including SQL review, follow-up analysis, pandas cross-check, and weekly automation. They do not include the separate ChatGPT exchange recorded in an earlier draft, so ChatGPT's specific coding/debugging contribution remains owner-recorded rather than independently evidenced.
- No separate independent no-AI response was located. Its preservation cannot be verified; add the original separately if required by the assessment. It has not been reconstructed.
- `FINAL_SUBMISSION.md` is prepared, but its actual-completion-time placeholder and independent no-AI response placeholder require owner input. No truthful time-spent value was supplied, so none is stated.
- GitHub Actions scheduling, remote write permissions, artifact upload, and live deployment remain unverified. Only YAML parsing and a local Git persistence simulation were completed.

**Submission-readiness conclusion:** the analytical outputs and local automation are verified, and a consolidated submission draft is ready for owner completion. Before public submission, redact the private chat URL/browser chrome from any screenshots selected for inclusion. The owner should confirm the ChatGPT attribution, fill the completion-time placeholder, and supply the original independent no-AI response if required. Live Actions deployment is also outstanding if the assessment expects it.
