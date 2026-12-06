 /*Objective: Calculate the month-wise count of new rentals started and monthly revenue collected from successful payments. AI-native-Analytics-Intern-assignment.pdf */

-- Part A: Question 1
-- SQL Dialect: SQLite
-- Monthly new rentals and collected revenue

WITH RECURSIVE

date_bounds AS (
    SELECT
        MIN(month) AS first_month,
        MAX(month) AS last_month
    FROM (
        SELECT DATE(start_date, 'start of month') AS month
        FROM rentals

        UNION ALL

        SELECT DATE(payment_date, 'start of month')
        FROM payments
    )
),

months(month) AS (
    SELECT first_month
    FROM date_bounds
    WHERE first_month IS NOT NULL

    UNION ALL

    SELECT DATE(month, '+1 month')
    FROM months, date_bounds
    WHERE month < last_month
),

monthly_rentals AS (
    SELECT
        STRFTIME('%Y-%m', start_date) AS month,
        COUNT(*) AS new_rentals
    FROM rentals
    GROUP BY 1
),

monthly_revenue AS (
    SELECT
        STRFTIME('%Y-%m', payment_date) AS month,
        SUM(amount) AS collected_revenue
    FROM payments
    WHERE LOWER(TRIM(status)) = 'success'
    GROUP BY 1
)

SELECT
    STRFTIME('%Y-%m', m.month) AS month,
    COALESCE(r.new_rentals, 0) AS new_rentals,
    COALESCE(p.collected_revenue, 0) AS collected_revenue
FROM months m

LEFT JOIN monthly_rentals r
    ON STRFTIME('%Y-%m', m.month) = r.month

LEFT JOIN monthly_revenue p
    ON STRFTIME('%Y-%m', m.month) = p.month

ORDER BY m.month;
