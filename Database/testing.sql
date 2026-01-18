WITH customer_summary AS (
    SELECT
        o.customer_person_id,
        COUNT(o.order_id) AS total_orders,
        SUM(o.total_amount) AS total_spent
    FROM orders o
    GROUP BY o.customer_person_id
    HAVING COUNT(o.order_id) >= 2 AND SUM(o.total_amount) > 500
)
SELECT
    u.person_id,
    u.first_name, u.last_name,
    cs.total_orders,
    cs.total_spent
FROM customer_summary cs
JOIN users u ON u.person_id = cs.customer_person_id
ORDER BY cs.total_spent DESC;