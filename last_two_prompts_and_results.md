# Last Two Prompts and Results

> This file preserves concise prompt and result summaries. The [sanitized prompt screenshots](Prompt/redacted/) contain supporting prompt and response evidence; this Markdown file is not a verbatim transcript.

## Prompt 1 — Weekly channel report

Add `weekly_channel_report.py` to `python/`. It should:

- Check data quality first and stop with exit code 2 if metrics are untrustworthy.
- Run the existing `sql/channel_analysis.sql` against the CSV data in in-memory SQLite.
- Save one per-channel snapshot per run date in `outputs/channel_history.csv`.
- Compare recent and baseline payment success rates and alert on significant drops.
- Alert on large average closed-rental duration drops since the previous run.
- Write alerts to `outputs/weekly_alerts.txt`, exit 1 when an alert fires, and otherwise exit 0.

The prompt also supplied the complete script, scheduling examples, alert thresholds, expected test scenarios, and known limitations.

### Result

Added [python/weekly_channel_report.py](python/weekly_channel_report.py). It normalizes payment statuses like the SQL, replaces same-date history rather than duplicating it, and clears stale alert files when a run has no alerts.

Validated in a temporary project copy: normal run and rerun, duplicate-payment exit code, simulated payment-drop alert, duration-drop alert, and stale-alert cleanup. Project outputs were left untouched.

## Prompt 2 — Slack and email notifications

Add both optional notification channels to the weekly report, enabled only by environment variables. Notify on performance alerts, data-quality failures, and unexpected crashes. Support `NOTIFY_ON_SUCCESS=1` for an "all OK" message.

Slack uses `SLACK_WEBHOOK_URL`. Email uses `ALERT_EMAIL_TO`, `SMTP_USER`, and `SMTP_PASSWORD`, with optional `SMTP_HOST` and `SMTP_PORT` (Gmail STARTTLS defaults). Keep credentials out of the source and repository. Notification failures must not hide report results or change the report's exit code. The prompt included setup guidance for Slack, Gmail, Windows, cron, and GitHub Actions, plus tests requested for both channels.

### Result

Updated [python/weekly_channel_report.py](python/weekly_channel_report.py) with opt-in Slack and email delivery. Notifications cover alerts, data-quality errors, unexpected crashes, and optional success messages. Notification errors are reported without logging webhook URLs or passwords, and do not mask report outcomes.

Validated with a local webhook receiver and mocked SMTP for success, alert, data-quality, and crash notifications. Also verified that an unreachable local webhook leaves the alert file and exit code intact. No real messages were sent; project outputs were untouched. The changes have not been pushed.
