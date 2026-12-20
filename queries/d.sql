SELECT i.item_id, i.title
FROM dim_item i
LEFT JOIN fact_borrow f ON f.item_key = i.item_key
WHERE f.item_key IS NULL;