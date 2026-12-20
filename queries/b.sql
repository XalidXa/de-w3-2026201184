WITH item_month AS (
    SELECT d.year_month, i.title, COUNT(*) AS borrow_cnt
    FROM fact_borrow f
    JOIN dim_date d ON d.date_key = f.date_key
    JOIN dim_item i ON i.item_key = f.item_key
    GROUP BY d.year_month, i.title
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY year_month ORDER BY borrow_cnt DESC) AS rnk
    FROM item_month
)
SELECT * FROM ranked WHERE rnk <= 3 ORDER BY year_month, rnk, title;