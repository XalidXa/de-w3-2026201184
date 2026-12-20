SELECT p.person_id, d.year_month,
       COUNT(*) AS cnt, SUM(f.amount) AS revenue
FROM fact_borrow f
JOIN dim_person p ON p.person_key = f.person_key
JOIN dim_date d ON d.date_key = f.date_key
WHERE f.person_key = 5
GROUP BY p.person_id, d.year_month
ORDER BY d.year_month;
