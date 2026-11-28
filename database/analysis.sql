
-- ============================================================
-- BANKING TRANSACTION ANALYTICS
-- Database: PostgreSQL
-- Dataset: 100,000 synthetic banking transactions
-- Period: 2024-01-01 to 2026-11-27
-- ============================================================


-- 1. Overview of completed transactions

SELECT
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_amount,
    ROUND(AVG(amount), 2) AS avg_amount,
    MIN(amount) AS min_amount,
    MAX(amount) AS max_amount
FROM transactions
WHERE status = 'Completed';


-- 2. Transaction success rate

SELECT
    COUNT(*) AS total_transactions,
    COUNT(CASE WHEN status = 'Completed' THEN 1 END)
        AS completed_transactions,
    COUNT(CASE WHEN status = 'Failed' THEN 1 END)
        AS failed_transactions,
    COUNT(CASE WHEN status = 'Pending' THEN 1 END)
        AS pending_transactions,
    ROUND(
        100.0 * COUNT(
            CASE WHEN status = 'Completed' THEN 1 END
        ) / COUNT(*), 2
    ) AS success_rate
FROM transactions;


-- 3. Cash flow analysis

SELECT
    SUM(CASE
        WHEN direction = 'Incoming' THEN amount
        ELSE 0
    END) AS total_incoming,

    SUM(CASE
        WHEN direction = 'Outgoing' THEN amount
        ELSE 0
    END) AS total_outgoing,

    SUM(CASE
        WHEN direction = 'Incoming' THEN amount
        WHEN direction = 'Outgoing' THEN -amount
        ELSE 0
    END) AS net_cash_flow

FROM transactions
WHERE status = 'Completed';


-- 4. Payment method analysis

SELECT
    pm.method_name,
    COUNT(t.transaction_id) AS total_transactions,
    SUM(t.amount) AS total_amount,
    ROUND(AVG(t.amount), 2) AS avg_amount
FROM transactions t
JOIN payment_methods pm
    ON t.payment_method_id = pm.payment_method_id
WHERE t.status = 'Completed'
GROUP BY pm.method_name
ORDER BY total_transactions DESC;


-- 5. Payment method share

SELECT
    pm.method_name,
    COUNT(*) AS total_transactions,
    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER(), 2
    ) AS payment_share
FROM transactions t
JOIN payment_methods pm
    ON t.payment_method_id = pm.payment_method_id
WHERE t.status = 'Completed'
GROUP BY pm.method_name
ORDER BY payment_share DESC;


-- 6. Top 10 most active customers

SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    COUNT(DISTINCT a.account_number)
        AS accounts_with_transactions,
    COUNT(t.transaction_id) AS total_transactions,
    SUM(t.amount) AS total_amount,
    ROUND(AVG(t.amount), 2) AS avg_amount
FROM customers c
JOIN accounts a
    ON c.customer_id = a.customer_id
JOIN transactions t
    ON a.account_number = t.account_number
WHERE t.status = 'Completed'
GROUP BY
    c.customer_id,
    c.first_name,
    c.last_name
ORDER BY total_transactions DESC, c.customer_id
LIMIT 10;


-- 7. Customer age analysis

WITH customer_age AS (
    SELECT
        customer_id,
        EXTRACT(YEAR FROM AGE(
            DATE '2026-11-27', birth_date
        )) AS age
    FROM customers
),
age_groups AS (
    SELECT
        customer_id,
        CASE
            WHEN age < 30 THEN '18-29'
            WHEN age < 45 THEN '30-44'
            WHEN age < 60 THEN '45-59'
            ELSE '60+'
        END AS age_group
    FROM customer_age
)

SELECT
    ag.age_group,
    COUNT(DISTINCT ag.customer_id) AS total_customers,
    COUNT(t.transaction_id) AS total_transactions,
    COALESCE(SUM(t.amount), 0) AS total_amount,
    ROUND(AVG(t.amount), 2) AS avg_amount,
    ROUND(
        COUNT(t.transaction_id)::NUMERIC /
        COUNT(DISTINCT ag.customer_id), 2
    ) AS transactions_per_customer
FROM age_groups ag
LEFT JOIN accounts a
    ON ag.customer_id = a.customer_id
LEFT JOIN transactions t
    ON a.account_number = t.account_number
    AND t.status = 'Completed'
GROUP BY ag.age_group
ORDER BY ag.age_group;


-- 8. Payment preferences by age group

WITH transaction_age AS (
    SELECT
        t.transaction_id,
        pm.method_name,
        EXTRACT(YEAR FROM AGE(
            t.date, c.birth_date
        )) AS age
    FROM transactions t
    JOIN accounts a
        ON t.account_number = a.account_number
    JOIN customers c
        ON a.customer_id = c.customer_id
    JOIN payment_methods pm
        ON t.payment_method_id = pm.payment_method_id
    WHERE t.status = 'Completed'
),
age_groups AS (
    SELECT
        transaction_id,
        method_name,
        CASE
            WHEN age < 30 THEN '18-29'
            WHEN age < 45 THEN '30-44'
            WHEN age < 60 THEN '45-59'
            ELSE '60+'
        END AS age_group
    FROM transaction_age
)

SELECT
    age_group,
    method_name,
    COUNT(*) AS total_transactions,
    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER(
            PARTITION BY age_group
        ), 2
    ) AS payment_share
FROM age_groups
GROUP BY age_group, method_name
ORDER BY age_group, payment_share DESC;


-- 9. Account type analysis

SELECT
    a.type AS account_type,
    COUNT(DISTINCT a.account_number) AS total_accounts,
    COUNT(t.transaction_id) AS total_transactions,
    COALESCE(SUM(t.amount), 0) AS total_amount,
    ROUND(AVG(t.amount), 2) AS avg_amount,
    ROUND(
        COUNT(t.transaction_id)::NUMERIC /
        COUNT(DISTINCT a.account_number), 2
    ) AS transactions_per_account
FROM accounts a
LEFT JOIN transactions t
    ON a.account_number = t.account_number
    AND t.status = 'Completed'
GROUP BY a.type
ORDER BY total_transactions DESC;


-- 10. Spending by merchant category

SELECT
    s.merchant_category,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT s.seller_id) AS total_sellers,
    SUM(t.amount) AS total_spending,
    ROUND(AVG(t.amount), 2) AS avg_spending,
    ROUND(
        100.0 * SUM(t.amount) /
        SUM(SUM(t.amount)) OVER(), 2
    ) AS spending_share
FROM transactions t
JOIN sellers s
    ON t.seller_id = s.seller_id
WHERE t.status = 'Completed'
    AND t.direction = 'Outgoing'
GROUP BY s.merchant_category
ORDER BY total_spending DESC;


-- 11. Top 3 merchants by category

WITH merchant_spending AS (
    SELECT
        s.seller_id,
        s.name,
        s.merchant_category,
        COUNT(t.transaction_id) AS total_transactions,
        SUM(t.amount) AS total_spending
    FROM sellers s
    JOIN transactions t
        ON s.seller_id = t.seller_id
    WHERE t.status = 'Completed'
        AND t.direction = 'Outgoing'
    GROUP BY
        s.seller_id,
        s.name,
        s.merchant_category
),
ranked_merchants AS (
    SELECT
        *,
        DENSE_RANK() OVER(
            PARTITION BY merchant_category
            ORDER BY total_spending DESC
        ) AS merchant_rank
    FROM merchant_spending
)

SELECT *
FROM ranked_merchants
WHERE merchant_rank <= 3
ORDER BY merchant_category, merchant_rank;


-- 12. Transaction failure rate by payment method

SELECT
    pm.method_name,
    COUNT(*) AS total_transactions,

    COUNT(*) FILTER (WHERE t.status = 'Completed')
        AS completed_transactions,

    COUNT(*) FILTER (WHERE t.status = 'Failed')
        AS failed_transactions,

    COUNT(*) FILTER (WHERE t.status = 'Pending')
        AS pending_transactions,

    ROUND(
        100.0 * COUNT(*) FILTER (WHERE t.status = 'Failed')
        / COUNT(*), 2
    ) AS failure_rate

FROM transactions t
JOIN payment_methods pm
    ON t.payment_method_id = pm.payment_method_id
GROUP BY pm.method_name
ORDER BY failure_rate DESC;


-- 13. Transactions by voivodeship

SELECT
    v.voivodeship,
    COUNT(t.transaction_id) AS total_transactions,
    COUNT(DISTINCT c.city_id) AS total_cities,
    SUM(t.amount) AS total_amount,
    ROUND(AVG(t.amount), 2) AS avg_amount,
    ROUND(
        100.0 * COUNT(t.transaction_id) /
        SUM(COUNT(t.transaction_id)) OVER(), 2
    ) AS transaction_share
FROM transactions t
JOIN cities c
    ON t.city_id = c.city_id
JOIN voivodeships v
    ON c.voivodeship_id = v.voivodeship_id
WHERE t.status = 'Completed'
GROUP BY v.voivodeship
ORDER BY total_transactions DESC;


-- 14. Transactions outside home city

SELECT
    hc.city AS home_city,
    v.voivodeship,
    COUNT(t.transaction_id) AS total_transactions,

    COUNT(*) FILTER (
        WHERE tc.city_id = hc.city_id
    ) AS local_transactions,

    COUNT(*) FILTER (
        WHERE tc.city_id <> hc.city_id
    ) AS non_local_transactions,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE tc.city_id <> hc.city_id
        ) / COUNT(*), 2
    ) AS non_local_share

FROM transactions t
JOIN accounts a
    ON t.account_number = a.account_number
JOIN customers c
    ON a.customer_id = c.customer_id
JOIN cities hc
    ON c.city_id = hc.city_id
JOIN cities tc
    ON t.city_id = tc.city_id
JOIN voivodeships v
    ON hc.voivodeship_id = v.voivodeship_id
WHERE t.status = 'Completed'
GROUP BY hc.city_id, hc.city, v.voivodeship
ORDER BY non_local_share DESC;


-- 15. Monthly transaction growth (MoM)

WITH monthly_transactions AS (
    SELECT
        DATE_TRUNC('month', date)::DATE AS month,
        COUNT(*) AS total_transactions,
        SUM(amount) AS total_amount
    FROM transactions
    WHERE status = 'Completed'
    GROUP BY DATE_TRUNC('month', date)
),
monthly_comparison AS (
    SELECT
        *,
        LAG(total_amount) OVER(
            ORDER BY month
        ) AS previous_month_amount
    FROM monthly_transactions
)

SELECT
    month,
    total_transactions,
    total_amount,
    previous_month_amount,
    total_amount - previous_month_amount AS amount_change,
    ROUND(
        100.0 * (total_amount - previous_month_amount)
        / NULLIF(previous_month_amount, 0), 2
    ) AS mom_growth
FROM monthly_comparison
ORDER BY month;


-- 16. Running total and moving average

WITH monthly_transactions AS (
    SELECT
        DATE_TRUNC('month', date)::DATE AS month,
        COUNT(*) AS total_transactions,
        SUM(amount) AS total_amount
    FROM transactions
    WHERE status = 'Completed'
    GROUP BY DATE_TRUNC('month', date)
)

SELECT
    month,
    total_transactions,
    total_amount,

    SUM(total_amount) OVER(
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total,

    ROUND(
        AVG(total_amount) OVER(
            ORDER BY month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    ) AS moving_avg_3m

FROM monthly_transactions
ORDER BY month;


-- 17. Transaction anomaly detection using Z-score

WITH transaction_statistics AS (
    SELECT
        t.transaction_id,
        t.account_number,
        t.date,
        pm.method_name,
        t.direction,
        t.amount,

        AVG(t.amount) OVER(
            PARTITION BY pm.method_name, t.direction
        ) AS avg_amount,

        STDDEV_POP(t.amount) OVER(
            PARTITION BY pm.method_name, t.direction
        ) AS std_amount

    FROM transactions t
    JOIN payment_methods pm
        ON t.payment_method_id = pm.payment_method_id
    WHERE t.status = 'Completed'
),
transaction_scores AS (
    SELECT
        *,
        (amount - avg_amount)
        / NULLIF(std_amount, 0) AS z_score
    FROM transaction_statistics
)

SELECT
    transaction_id,
    account_number,
    date,
    method_name,
    direction,
    amount,
    ROUND(avg_amount, 2) AS avg_amount,
    ROUND(std_amount, 2) AS std_amount,
    ROUND(z_score, 2) AS z_score
FROM transaction_scores
WHERE z_score > 3
ORDER BY z_score DESC;


-- 18. RFM customer segmentation

WITH customer_rfm AS (
    SELECT
        c.customer_id,
        c.first_name,
        c.last_name,
        DATE '2026-11-27' - MAX(t.date)::DATE AS recency,
        COUNT(t.transaction_id) AS frequency,
        SUM(t.amount) AS monetary
    FROM customers c
    JOIN accounts a
        ON c.customer_id = a.customer_id
    JOIN transactions t
        ON a.account_number = t.account_number
    WHERE t.status = 'Completed'
        AND t.direction = 'Outgoing'
    GROUP BY
        c.customer_id,
        c.first_name,
        c.last_name
),
rfm_scores AS (
    SELECT
        *,
        NTILE(5) OVER(
            ORDER BY recency DESC, customer_id
        ) AS r_score,

        NTILE(5) OVER(
            ORDER BY frequency ASC, customer_id
        ) AS f_score,

        NTILE(5) OVER(
            ORDER BY monetary ASC, customer_id
        ) AS m_score
    FROM customer_rfm
)

SELECT
    *,
    r_score + f_score + m_score AS total_rfm_score,

    CASE
    WHEN r_score >= 4 AND f_score >= 4
        AND m_score >= 4 THEN 'Champions'

    WHEN r_score <= 2 AND f_score >= 4
        THEN 'At Risk'

    WHEN f_score >= 4 AND m_score >= 4
        THEN 'High Value Customers'

    WHEN r_score >= 4 AND f_score <= 2
        THEN 'Potential Customers'

    WHEN r_score <= 2 AND f_score <= 2
        THEN 'Inactive Customers'

    ELSE 'Regular Customers'
END AS customer_segment

FROM rfm_scores
ORDER BY total_rfm_score DESC, customer_id;



-- 19. Cohort analysis and customer retention

WITH customer_activity AS (
    SELECT DISTINCT
        a.customer_id,
        DATE_TRUNC('month', t.date)::DATE AS activity_month
    FROM transactions t
    JOIN accounts a
        ON t.account_number = a.account_number
    WHERE t.status = 'Completed'
),
customer_cohorts AS (
    SELECT
        customer_id,
        MIN(activity_month) AS cohort_month
    FROM customer_activity
    GROUP BY customer_id
),
cohort_sizes AS (
    SELECT
        cohort_month,
        COUNT(*) AS cohort_size
    FROM customer_cohorts
    GROUP BY cohort_month
),
cohort_activity AS (
    SELECT
        cc.cohort_month,
        ca.activity_month,
        COUNT(DISTINCT ca.customer_id) AS active_customers
    FROM customer_activity ca
    JOIN customer_cohorts cc
        ON ca.customer_id = cc.customer_id
    GROUP BY cc.cohort_month, ca.activity_month
),
cohort_calendar AS (
    SELECT
        cs.cohort_month,
        cs.cohort_size,
        gs.activity_month::DATE AS activity_month
    FROM cohort_sizes cs
    CROSS JOIN LATERAL GENERATE_SERIES(
        cs.cohort_month::TIMESTAMP,
        TIMESTAMP '2026-11-01',
        INTERVAL '1 month'
    ) AS gs(activity_month)
)

SELECT
    cc.cohort_month,
    (
        EXTRACT(YEAR FROM AGE(
            cc.activity_month, cc.cohort_month
        )) * 12
        + EXTRACT(MONTH FROM AGE(
            cc.activity_month, cc.cohort_month
        ))
    )::INTEGER AS month_number,
    cc.cohort_size,
    COALESCE(ca.active_customers, 0) AS active_customers,
    ROUND(
        100.0 * COALESCE(ca.active_customers, 0)
        / cc.cohort_size, 2
    ) AS retention_rate
FROM cohort_calendar cc
LEFT JOIN cohort_activity ca
    ON cc.cohort_month = ca.cohort_month
    AND cc.activity_month = ca.activity_month
ORDER BY cc.cohort_month, month_number;


-- 20. Create analytical view

CREATE OR REPLACE VIEW transaction_details AS
SELECT
    t.transaction_id,
    t.date AS transaction_date,
    t.amount,
    t.status AS transaction_status,
    t.direction,

    a.account_number,
    a.type AS account_type,
    a.opening_date,
    a.account_status,

    c.customer_id,
    c.first_name,
    c.last_name,
    c.gender,
    c.birth_date,
    c.registration_date,

    EXTRACT(YEAR FROM AGE(
        t.date, c.birth_date
    ))::INTEGER AS customer_age,

    hc.city AS home_city,
    hv.voivodeship AS home_voivodeship,

    pm.method_name AS payment_method,

    s.seller_id,
    s.name AS seller_name,
    s.merchant_category,

    tc.city AS transaction_city,
    tv.voivodeship AS transaction_voivodeship

FROM transactions t
JOIN accounts a
    ON t.account_number = a.account_number
JOIN customers c
    ON a.customer_id = c.customer_id
JOIN cities hc
    ON c.city_id = hc.city_id
JOIN voivodeships hv
    ON hc.voivodeship_id = hv.voivodeship_id
JOIN payment_methods pm
    ON t.payment_method_id = pm.payment_method_id
LEFT JOIN sellers s
    ON t.seller_id = s.seller_id
LEFT JOIN cities tc
    ON t.city_id = tc.city_id
LEFT JOIN voivodeships tv
    ON tc.voivodeship_id = tv.voivodeship_id;


-- ============================================================
-- FINAL VALIDATION
-- ============================================================

SELECT
    (SELECT COUNT(*) FROM voivodeships) AS voivodeships,
    (SELECT COUNT(*) FROM cities) AS cities,
    (SELECT COUNT(*) FROM customers) AS customers,
    (SELECT COUNT(*) FROM accounts) AS accounts,
    (SELECT COUNT(*) FROM payment_methods) AS payment_methods,
    (SELECT COUNT(*) FROM sellers) AS sellers,
    (SELECT COUNT(*) FROM transactions) AS transactions,
    (SELECT COUNT(*) FROM transaction_details) AS view_records;
