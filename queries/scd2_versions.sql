WITH cnt AS (
    SELECT person_id, COUNT(*) AS versions
    FROM dim_person
    GROUP BY person_id
)
SELECT p.*
FROM dim_person p
JOIN cnt USING (person_id)
WHERE cnt.versions = (SELECT MAX(versions) FROM cnt)
ORDER BY p.person_id, p.valid_from;