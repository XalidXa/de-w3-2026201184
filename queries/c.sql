WITH monthly AS (
    SELECT f.branch, d.year_month, COUNT(*) AS cnt
    FROM fact_borrow f
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY f.branch, d.year_month
),
with_prev AS (
    SELECT *, LAG(cnt) OVER (PARTITION BY branch ORDER BY year_month) AS prev_cnt
    FROM monthly
)
SELECT branch, year_month, cnt, prev_cnt,
       ROUND(100.0 * (cnt - prev_cnt) / NULLIF(prev_cnt, 0), 2) AS growth_pct
FROM with_prev
ORDER BY branch, year_month;