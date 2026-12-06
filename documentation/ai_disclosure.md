# AI Use Disclosure

This disclosure distinguishes screenshot-backed work, earlier project notes, and the project owner's reported execution.

| Tool or contributor | Recorded contribution | Evidence and limits |
|---|---|---|
| Claude Sonnet 5.5 | Reviewed the owner-written channel SQL, checked joins and active-rental handling, discussed interpretation and additional business inputs, and supplied initial pandas cross-check and weekly-report scripts. | The [sanitized prompt screenshots](../Prompt/redacted/) document the prompts and responses. Claude's exploratory sensitivity/statistical figures are not treated as verified outputs unless reproduced in the maintained analysis. |
| ChatGPT | An earlier Part D draft attributes channel-SQL assistance and a schema-name debugging episode to ChatGPT. | The uploaded screenshots document Claude and the later Copilot audit, not the separate ChatGPT exchange. The exact ChatGPT prompt/generated SQL and the claimed debugging sequence are not independently corroborated; treat this attribution as unverified pending the owner's confirmation or source transcript. |
| Copilot SDK in VS Code | Performed the later technical audit and approved hardening/documentation changes, including primary-key validation, stale-alert handling, workflow configuration, and this disclosure. | Python 3.12.6, pandas, SQLite, PowerShell, Pylance diagnostics, and a local Git persistence simulation were used for checks. No live GitHub Actions run or notification delivery was performed. |
| Project owner | Wrote the initial channel SQL, supplied the requirements and source data, approved the audit corrections, and reports running the local weekly report with exit 0, five history rows, and no performance alerts. | The local run is owner-reported; a separate disposable-copy run is documented in the [verification report](./final_verification_report.md). |

## Boundaries

- The pandas cross-check matched all 25 metrics across five channels in a disposable copy.
- The 332 post-closure payment records and 21-day data-age warning are warnings, not confirmed data errors.
- Slack and email were tested with mocked services only; no real messages were sent.
- Workflow history persistence was tested with a local Git simulation; GitHub Actions deployment and artifact upload remain unverified.
- The uploaded originals contained browser chrome, sidebar chat history, and a private chat URL/session identifier. The sanitized copies remove those details; the raw originals are excluded from Git.
- The independent no-AI response was not located as a separate file. Its preservation cannot be verified; it has not been reconstructed.
- No personal time-spent figure is stated because none was supplied or verified.

See [AI-native working](./ai_native_working.md) for prompt excerpts, response summaries, debugging evidence, and correction history.
