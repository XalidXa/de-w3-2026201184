WITH scd2 AS (
    SELECT p.branch, SUM(f.amount) AS revenue_scd2
    FROM fact_borrow f
    JOIN dim_person p ON p.person_key = f.person_key
    GROUP BY p.branch
),
scd1 AS (
    SELECT c.branch, SUM(f.amount) AS revenue_scd1
    FROM fact_borrow f
    JOIN dim_person v ON v.person_key = f.person_key
    JOIN dim_person c ON c.person_id = v.person_id AND c.is_current
    GROUP BY c.branch
)
SELECT COALESCE(a.branch, b.branch) AS branch,
       a.revenue_scd2, b.revenue_scd1,
       a.revenue_scd2 - b.revenue_scd1 AS diff
FROM scd2 a
FULL JOIN scd1 b ON a.branch = b.branch
ORDER BY branch;