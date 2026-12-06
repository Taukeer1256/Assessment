# Part D — AI-native Working

## 1. Selected Task

Part A.3 — Acquisition Channel Performance Analysis.

The objective was to identify which customer acquisition channel had the highest payment success rate and the longest average rental duration.

## 2. AI Tool Used

ChatGPT was used to assist with SQL query development, debugging and interpretation of analytical results.

The tool helped structure the customer, rental and payment joins, calculate payment success rates and aggregate completed rental durations.

## 3. Actual Prompts Used

[Insert the original prompts or screenshots from the ChatGPT conversation used during the acquisition channel analysis.]

## 4. AI Error and How I Identified It

The initial AI-generated SQL query assumed that the customers table contained a column named `acquisition_channel`.

Executing the query produced the following error:

`sqlite3.OperationalError: no such column: acquisition_channel`

Rather than assuming the generated query was correct, I inspected the actual SQLite database schema using:

```sql
PRAGMA table_info(customers);
```

The schema inspection confirmed that the correct column name was `channel`.

## 5. Correction

The SQL query was corrected to use:

```sql
channel AS acquisition_channel
```

The corrected implementation calculated payment success rates and average completed rental durations separately to avoid weighting rental duration by the number of payment records.

I executed the corrected query and reviewed the results.

## 6. Verified Results

Meta Ads ranked first across both measured performance indicators:

| Metric | Result |
|---|---:|
| Total payment attempts | 416 |
| Successful payments | 379 |
| Payment success rate | 91.11% |
| Completed rentals | 81 |
| Average completed rental duration | 138.89 days |

The results were subsequently reproduced during a separate AI-assisted technical audit.

Average duration was restricted to valid, closed rentals. Active rentals were excluded because their final duration was unknown. The results indicate observed channel performance rather than channel profitability.

## 7. What I Would Automate Next

If this were a weekly task, I would automate acquisition channel performance reporting using a scheduled Python and SQL workflow.

The workflow would ingest updated customer, rental and payment data, validate data quality, calculate channel-level performance metrics and generate a weekly summary.

It would flag significant changes in payment success rates and completed rental durations for analyst review.

## 8. Key Learning

AI accelerated SQL development and debugging, but its assumptions about the database schema required verification. Executing queries, inspecting actual column names and independently checking results were essential to ensuring analytical accuracy.