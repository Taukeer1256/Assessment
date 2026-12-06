# Part D — AI-Native Working Record

## Task and evidence

The selected task was Part A.3: compare acquisition channels by payment success and average completed-rental duration. The sanitized [prompt screenshots](../Prompt/redacted/) contain 36 captures from the Claude conversation and the later VS Code/Copilot audit. The visible Claude model label is Sonnet 5.5.

The screenshots show requests to review the owner-written SQL, assess active-rental bias and channel interpretation, independently recalculate metrics from the original CSVs, build a non-writing pandas cross-check, and automate weekly monitoring. Verbatim prompt excerpts are included in [FINAL_SUBMISSION.md](../FINAL_SUBMISSION.md); the complete sanitized screenshot sequence is in [Prompt/redacted/](../Prompt/redacted/). [last_two_prompts_and_results.md](../last_two_prompts_and_results.md) summarizes later prompts and results rather than serving as a transcript.

## AI responses and analytical review

Claude reviewed the existing SQL joins and reported that the payment chain preserved all 2,155 payment rows, with channel attached through rental and customer records. It noted that rental duration was calculated separately from payment counts, avoiding payment-weighted rental averages.

Claude cautioned that closed-rental-only duration is subject to censoring and start-date composition, and that payment success plus duration alone cannot establish overall channel value. It recommended wording the result as the **highest observed** channel and considering acquisition spend, margin, closure reasons, payment recovery, customer mix, and channel incrementality. Those cautions are consistent with the final [business diagnosis](./business_diagnosis.md).

Claude then supplied an independent CSV-based recalculation and the pandas cross-check. The repository’s current cross-check was run again in a disposable copy: all 25 comparisons across five channels matched, with exact count agreement and the documented 0.005 tolerance for rounded rates and durations.

The screenshots also show Claude identifying 332 payments dated after rental end dates and suggesting further review. This remains a warning, not a confirmed data error: the CSVs do not establish whether the records reflect billing/settlement timing or invalid data. Claude included additional exploratory significance and duration-sensitivity figures; those figures are not used as verified findings here because they were not reproduced in the maintained analysis.

## Debugging record

An earlier draft of this document attributed a missing `acquisition_channel` column error and a `PRAGMA table_info(customers)` check to ChatGPT. The uploaded screenshots show Claude reviewing an SQL query the project owner had written; they do not contain the separate ChatGPT exchange. The ChatGPT-specific error and correction remain recorded in that earlier project draft but are not corroborated by the supplied screenshots. The exact ChatGPT prompt and generated SQL are not available, so they are not reconstructed here.

## Audit findings and corrections

The exact final technical-audit prompt and initial result are preserved in [final.md](../final.md): **10 PASS and 4 FAIL**. The failures were stale alerts after data-quality errors, duplicate customer/rental IDs that could multiply joins, missing GitHub Actions history persistence, and missing statistical-assumptions documentation.

After approval, the weekly report and pandas cross-check gained missing/duplicate primary-key checks and validated joins; stale alerts are cleared before processing; a scheduled/manual workflow and history persistence were added; and statistical/security documentation was completed. See the [final verification report](./final_verification_report.md) for before-and-after results.

## Local results and limits

In a disposable copy, the cross-check exited 0 with **25/25 metrics matching**. The weekly report exited 0, wrote five history rows for the data date, and raised no performance alert. The warnings were:

- **332 payments dated after their rental end date**; warning only, not a confirmed data error.
- The newest payment was dated **2026-11-15**; on **2026-12-06** it was 21 days old, exceeding the 14-day stale-data warning threshold.

The project owner separately reports an original-workspace run with exit 0, five history rows, and no performance alerts. Slack/email were tested with mocked services. History persistence was tested through a local Git simulation; no live notification or GitHub Actions run was performed. The detailed statistical limitations are in [weekly_channel_monitoring.md](./weekly_channel_monitoring.md).

The uploaded originals exposed browser chrome, sidebar chat history, and a temporary scratch path. The versions in [Prompt/redacted/](../Prompt/redacted/) crop or redact those details. The unredacted source captures remain local and are excluded from Git.

## Tool attribution and reflection

The screenshots document Claude (Sonnet 5.5) reviewing the SQL and providing initial versions of the pandas cross-check and weekly report. The repository’s earlier Part D draft records ChatGPT SQL assistance, but the separate ChatGPT exchange is not present in the screenshot folder.

The later code audit and approved hardening were performed with the Copilot SDK in VS Code. Pylance was used for Python diagnostics; runtime checks used Python, pandas, and SQLite in temporary copies; workflow persistence was simulated with a local Git remote. The project owner supplied the requirements, approved the fixes, and reports running the local workflow.

The independent no-AI response was not located as a separate repository file. Its preservation cannot be verified, and it has not been recreated. No time-spent figure is recorded or inferred. The main lesson was to verify AI suggestions against the real schema and source data, and to separate confirmed errors from warnings and exploratory statistical outputs.
