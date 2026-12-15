-- Pre-aggregated delivery times per factory x product x destination.
-- Grain: one row per (factory, product, client location).
DROP MATERIALIZED VIEW IF EXISTS dw.mv_delivery_times;

CREATE MATERIALIZED VIEW dw.mv_delivery_times AS
SELECT fa.factory_id,
       fa.name                                          AS factory,
       fa.location                                      AS from_location,
       p.product_id,
       p.name                                           AS product,
       c.address                                        AS to_location,
       COUNT(*)                                         AS deliveries,
       SUM(f.quantity)                                  AS total_qty,
       ROUND(AVG(f.delivery_date - f.arrival_date), 1)  AS avg_days,
       MIN(f.delivery_date - f.arrival_date)            AS min_days,
       MAX(f.delivery_date - f.arrival_date)            AS max_days,
       MIN(f.delivery_date)                             AS first_delivery,
       MAX(f.delivery_date)                             AS last_delivery
FROM dw.fact_deliveries f
JOIN dw.dim_factory fa ON fa.factory_key = f.factory_key
JOIN dw.dim_product p  ON p.product_key  = f.product_key
JOIN dw.dim_client  c  ON c.client_key   = f.client_key
GROUP BY fa.factory_id, fa.name, fa.location, p.product_id, p.name, c.address;

-- Materialized views do not update themselves: run after every load / update script.
-- REFRESH MATERIALIZED VIEW dw.mv_delivery_times;

-- Example: slowest routes for motors
-- SELECT * FROM dw.mv_delivery_times WHERE product ILIKE 'Motor%' ORDER BY avg_days DESC;
