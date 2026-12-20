WITH monthly AS (
    SELECT f.branch, d.year_month,
           COUNT(*) AS events, SUM(f.amount) AS revenue
    FROM fact_borrow f
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY f.branch, d.year_month
)
SELECT * FROM monthly ORDER BY year_month, branch;