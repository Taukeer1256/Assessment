
-- Part A: Question 3
-- SQL Dialect: SQLite
-- Acquisition Channel Performance
-- Meta Ads recorded the highest payment success rate (91.11%) and the longest
-- average completed rental duration (138.89 days). Average rental duration is
-- calculated only across valid, closed rentals. Active rentals are excluded
-- because their final duration is unknown. This may introduce completed-rental
-- selection bias. These metrics do not establish channel profitability or
-- current active-rental tenure.

WITH customer_base AS (
    SELECT
        customer_id,
        channel AS acquisition_channel
    FROM customers
),

payment_metrics AS (
    SELECT
        c.acquisition_channel,
        COUNT(*) AS total_payments,

        SUM(
            CASE
                WHEN LOWER(TRIM(p.status)) = 'success'
                THEN 1
                ELSE 0
            END
        ) AS successful_payments

    FROM customer_base c

    JOIN rentals r
        ON c.customer_id = r.customer_id

    JOIN payments p
        ON r.rental_id = p.rental_id

    GROUP BY c.acquisition_channel
),

rental_metrics AS (
    SELECT
        c.acquisition_channel,
        COUNT(*) AS closed_rentals,

        AVG(
            JULIANDAY(r.end_date) -
            JULIANDAY(r.start_date)
        ) AS avg_rental_duration_days

    FROM customer_base c

    JOIN rentals r
        ON c.customer_id = r.customer_id

    WHERE LOWER(TRIM(r.status)) = 'closed'
        AND r.end_date IS NOT NULL
        AND DATE(r.end_date) >= DATE(r.start_date)

    GROUP BY c.acquisition_channel
),

channels AS (
    SELECT DISTINCT acquisition_channel
    FROM customer_base
)

SELECT
    c.acquisition_channel,

    COALESCE(p.total_payments, 0)
        AS total_payments,

    COALESCE(p.successful_payments, 0)
        AS successful_payments,

    ROUND(
        100.0 * p.successful_payments /
        NULLIF(p.total_payments, 0),
        2
    ) AS payment_success_rate,

    COALESCE(r.closed_rentals, 0)
        AS closed_rentals,

    ROUND(
        r.avg_rental_duration_days,
        2
    ) AS avg_rental_duration_days

FROM channels c

LEFT JOIN payment_metrics p
    ON c.acquisition_channel =
       p.acquisition_channel

LEFT JOIN rental_metrics r
    ON c.acquisition_channel =
       r.acquisition_channel

ORDER BY payment_success_rate DESC;
