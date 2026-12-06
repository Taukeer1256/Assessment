
-- Part A: Question 2
-- SQL Dialect: SQLite
-- Customer cohort closure analysis
-- Deadline means signup date plus three calendar months, not 90 days.
-- A qualifying customer must have at least one rental and have all recorded
-- rentals closed by its individual deadline.
-- The latest recorded event (2026-11-15) is used only as an assumed observation cutoff.

WITH data_cutoff AS (
    SELECT MAX(event_date) AS cutoff_date
    FROM (
        SELECT DATE(signup_date) AS event_date
        FROM customers

        UNION ALL

        SELECT DATE(start_date)
        FROM rentals

        UNION ALL

        SELECT DATE(payment_date)
        FROM payments
    )
),

customer_base AS (
    SELECT
        customer_id,
        DATE(signup_date) AS signup_date,
        STRFTIME('%Y-%m', signup_date) AS cohort_month,
        DATE(signup_date, '+3 months') AS deadline
    FROM customers
),

customer_metrics AS (
    SELECT
        c.customer_id,
        c.cohort_month,
        c.signup_date,
        c.deadline,

        COUNT(r.rental_id) AS total_rentals,

        SUM(
            CASE
                WHEN r.rental_id IS NOT NULL
                    AND LOWER(TRIM(r.status)) = 'closed'
                    AND DATE(r.end_date) >= c.signup_date
                    AND DATE(r.end_date) <= c.deadline
                THEN 1
                ELSE 0
            END
        ) AS closed_within_3_months

    FROM customer_base c

    LEFT JOIN rentals r
        ON c.customer_id = r.customer_id

    CROSS JOIN data_cutoff d

    GROUP BY
        c.customer_id,
        c.cohort_month,
        c.signup_date,
        c.deadline
)

SELECT
    cm.cohort_month,

    COUNT(*) AS full_cohort_customers,

    SUM(
        CASE
            WHEN cm.deadline <= d.cutoff_date
            THEN 1
            ELSE 0
        END
    ) AS mature_customers,

    SUM(
        CASE
            WHEN cm.deadline <= d.cutoff_date
                AND cm.total_rentals > 0
                AND cm.total_rentals = cm.closed_within_3_months
            THEN 1
            ELSE 0
        END
    ) AS qualifying_customers,

    CASE
        WHEN SUM(CASE WHEN cm.deadline <= d.cutoff_date THEN 1 ELSE 0 END) = 0
        THEN NULL
        ELSE ROUND(
            100.0 * SUM(
                CASE
                    WHEN cm.deadline <= d.cutoff_date
                        AND cm.total_rentals > 0
                        AND cm.total_rentals = cm.closed_within_3_months
                    THEN 1
                    ELSE 0
                END
            ) / SUM(CASE WHEN cm.deadline <= d.cutoff_date THEN 1 ELSE 0 END),
            2
        )
    END AS closure_percentage,

    CASE
        WHEN SUM(CASE WHEN cm.deadline <= d.cutoff_date THEN 1 ELSE 0 END) = 0
            THEN 'insufficient_observation'
        WHEN SUM(CASE WHEN cm.deadline <= d.cutoff_date THEN 1 ELSE 0 END) < COUNT(*)
            THEN 'partially_observable'
        ELSE 'mature'
    END AS observation_status,

    d.cutoff_date AS assumed_observation_cutoff

FROM customer_metrics cm
CROSS JOIN data_cutoff d

GROUP BY cm.cohort_month, d.cutoff_date

ORDER BY cm.cohort_month;
