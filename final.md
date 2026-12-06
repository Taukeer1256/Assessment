# Final Repository Audit

> Historical pre-correction audit: this file records the initial **10 PASS / 4 FAIL** result and recommendations. The approved fixes and current status are recorded in [documentation/final_verification_report.md](documentation/final_verification_report.md).

## Prompt

````text
Perform a final technical audit of my Cityfurnish Analytics Assignment repository, focusing on the newly implemented AI-native automation.

Review python/weekly_channel_report.py and python/cross_check_channels.py.

Verify:

1. SQL and pandas channel metrics match exactly within the documented rounding tolerance.
2. Data-quality failures return exit code 2.
3. Performance alerts return exit code 1.
4. Successful execution returns exit code 0.
5. Repeated execution does not duplicate historical snapshots.
6. Stale alert files are removed.
7. Slack and email notifications work using mocked services.
8. Notification failures do not alter the original report exit code.
9. No credentials, passwords, webhook URLs or secrets are committed.
10. Duplicate customer IDs and rental IDs cannot inflate metrics.
11. Unexpected exceptions are handled correctly.
12. GitHub Actions scheduling preserves historical data across executions.
13. Statistical assumptions and limitations are documented.
14. All existing SQL and Python analytics remain unchanged and correct.
Run tests using temporary copies without modifying the original datasets. Do not send real Slack or email notifications.

Report each check as PASS, FAIL or NOT VERIFIED, with supporting evidence. Identify remaining bugs and recommend minimal corrections.

Do not add unnecessary features, fabricate test results or modify the independent no-AI response. Wait for my approval before changing any files.
````

## Result

**10 PASS · 4 FAIL.** Tests ran against temporary project copies. No source files or datasets were modified, and no real Slack/email messages were sent.

| # | Status | Evidence |
|---|---|---|
| 1. SQL/Pandas channel metrics | **PASS** | Regenerated the SQL output in a temporary copy and ran the pandas cross-check. All five channels and metrics matched; counts matched exactly and rounded values were within 0.005. See [channel SQL](sql/channel_analysis.sql) and [cross-check join/tolerance checks](python/cross_check_channels.py). |
| 2. Data-quality exit code | **PASS** | Injected a duplicate payment ID in a temporary copy; the weekly report exited **2**. |
| 3. Performance-alert exit code | **PASS** | Changed recent payments to failed in a temporary copy; the report wrote an alert and exited **1**. |
| 4. Successful-run exit code | **PASS** | The unmodified sample data completed with exit **0**. |
| 5. History idempotency | **PASS** | Two runs for the same data date left five channel rows and one run date. |
| 6. Stale alert cleanup | **FAIL** | A successful no-alert run removes an old alert. After a data-quality failure, however, an old `weekly_alerts.txt` remains. Cleanup occurs only on the success/no-alert path in [weekly_channel_report.py](python/weekly_channel_report.py). |
| 7. Slack/email mocks | **PASS** | A local webhook receiver and mocked SMTP verified success, alert, data-quality, and crash notifications, including STARTTLS, login, sender, recipient, subject, and body. |
| 8. Notification failure isolation | **PASS** | An unreachable local Slack endpoint preserved alert, data-quality, and crash outcomes (exit **1**, **2**, and **1**). A mocked SMTP failure also preserved alert exit **1**. The webhook URL was not logged. |
| 9. Committed secrets | **PASS, qualified** | Scanned committed text and current project text for high-confidence token, private-key, webhook, and password-value patterns; found none. The scripts use environment-variable names, not credential values. [`.gitignore`](.gitignore) currently ignores only `.venv/`, not `.env` files. |
| 10. Duplicate customer/rental IDs | **FAIL** | Source data has no duplicate keys. Injecting one duplicate `customer_id` or `rental_id` caused the weekly report to exit **0** and inflate payment totals from **2,155 to 2,160**. The cross-check’s row-count assertion detects these test cases, but the report’s data-quality checks only check duplicate payment IDs. |
| 11. Unexpected exceptions | **PASS** | An invalid SQL query triggered the crash hook, which attempted notifications and forwarded to the standard exception hook. A failed Slack notification did not hide the traceback or alter the process’s nonzero outcome. |
| 12. GitHub Actions history persistence | **FAIL** | No `.github/workflows` directory or scheduled workflow exists. A future GitHub-hosted run would not persist `outputs/channel_history.csv` between runs without committing it or using persistent storage. |
| 13. Statistical assumptions documented | **FAIL** | The report identifies a two-sided pooled z-test and thresholds, but I found no operational documentation of independence/normal-approximation assumptions, minimum expected successes/failures, or multiple-testing and repeated-weekly false-positive risks. |
| 14. Existing analytics unchanged/correct | **PASS** | `git diff` found no tracked project changes. All existing Python analytics ran in a temporary copy; monthly SQL/Python output, channel metrics, cohort output, and business-diagnosis output were independently checked and matched. |

### Minimal corrections to consider

1. Reject duplicate `customers.customer_id` and `rentals.rental_id` before running SQL; use validated many-to-one joins in pandas as an additional guard.
2. Clear or replace stale alert state on data-quality failure and unexpected crash, not only after a successful no-alert run.
3. If scheduled GitHub Actions are added, provide an explicit persistence method for history.
4. Document the z-test assumptions, sample-size limitations, and multiple-testing risk.
5. Add `.env`/`.env.*` ignore rules while allowing a sanitized example file.

No corrections were applied during this initial audit. The source data was not modified. The independent no-AI response was not located, so its preservation cannot be verified; no file identified as that response was edited. The project still has the previously untracked scripts and Markdown file; the changes have not been pushed.
