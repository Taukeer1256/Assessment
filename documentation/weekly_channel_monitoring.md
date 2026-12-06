# Weekly Channel Monitoring

## Scheduling and data freshness

The workflow runs at 03:30 UTC every Monday, which is 09:00 India Standard Time, and supports manual dispatch. It persists changed report state to the checked-out branch and uploads the history, alert state, and run log as artifacts, including when the report exits nonzero. Runs for the same ref are serialized to prevent concurrent history writes.

The workflow does not refresh `data/*.csv`. Scheduled monitoring is meaningful only if an approved ingestion process refreshes the source CSVs before the report runs. The report uses the latest payment date in the files as its data date; with unchanged input, a repeated run replaces that date's snapshot rather than creating a new week of observations.

Notifications are opt-in. Configure Slack and email credentials as GitHub Secrets (`SLACK_WEBHOOK_URL`, `ALERT_EMAIL_TO`, `SMTP_USER`, and `SMTP_PASSWORD`). `SMTP_HOST` and `SMTP_PORT` are optional; they default to Gmail STARTTLS settings. `NOTIFY_ON_SUCCESS` is an optional repository variable and is off unless set to `1`. No notification secrets are created or enabled by this project change.

## Payment-success test assumptions and limits

The alert compares the payment-success proportion in a recent 28-day window with the preceding 84-day baseline. It calculates a two-sided pooled two-proportion z-test p-value and requires a drop of at least five percentage points, a p-value below 0.05, and at least 20 payment rows in each window.

The z-test treats payment outcomes as independent Bernoulli observations and uses a pooled success proportion under the null hypothesis that both windows have the same success probability. Its normal approximation is reliable only when expected successes and failures are sufficiently large in both windows; a common minimum is five expected successes and five expected failures per window, with ten often preferred. The current minimum of 20 total payments does not guarantee those cell-count conditions, and the script does not currently enforce them. Low-count results should therefore be treated cautiously; an exact two-proportion method or an explicit expected-count guard is preferable when counts are small.

Independence is also questionable when the same customer or rental contributes repeated payments. Those observations may be correlated, making the effective sample size smaller than the payment-row count and the reported p-value too optimistic. The current test does not cluster by customer or rental.

Five channels are tested at a nominal 0.05 level, and the comparison repeats weekly. Even if each test were calibrated and tests were independent, the chance of at least one false positive across five tests in one week would be about 22.6%; repeated monitoring increases the long-run chance further. The channel tests may also be dependent. No multiple-testing adjustment is currently applied. Treat a triggered alert as a prompt to investigate, not proof of business deterioration; validate source freshness, counts, payment mix, and operational context before acting.

The duration alert is a fixed ten-day decrease in average duration among closed rentals since the previous snapshot, not a significance test. Active rentals have not completed and are excluded, so the measure has closed-rental selection/censoring bias. Changes in which rentals close, seasonality, or small samples can move the average without a true underlying deterioration.
