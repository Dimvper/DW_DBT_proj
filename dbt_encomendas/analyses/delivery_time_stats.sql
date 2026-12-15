-- Replaces SQL_stats_db.sql. Not built: run 'dbt compile', then copy the SQL from
-- target/compiled/encomendas/analyses/delivery_time_stats.sql into psql or Metabase.

-- Delivery time = delivery_date - arrival_date (days).
-- Facts join dims by surrogate key, so each delivery uses the client location / product
-- as they were at that time (SCD2). Grouping by business id (*_id) merges versions.

-- 1) Delivery time per route: factory -> client location
SELECT fa.name                                          AS factory,
       fa.location                                      AS from_location,
       c.address                                        AS to_location,
       COUNT(*)                                         AS deliveries,
       ROUND(AVG(f.delivery_date - f.arrival_date), 1)  AS avg_days,
       MIN(f.delivery_date - f.arrival_date)            AS min_days,
       MAX(f.delivery_date - f.arrival_date)            AS max_days
FROM {{ ref('fact_deliveries') }} f
JOIN {{ ref('dim_factory') }} fa ON fa.factory_key = f.factory_key
JOIN {{ ref('dim_client') }}  c  ON c.client_key   = f.client_key
GROUP BY fa.name, fa.location, c.address
ORDER BY avg_days DESC;

-- 2) Delivery time per product
SELECT p.product_id,
       p.name                                           AS product,
       COUNT(*)                                         AS deliveries,
       SUM(f.quantity)                                  AS total_qty,
       ROUND(AVG(f.delivery_date - f.arrival_date), 1)  AS avg_days,
       MAX(f.delivery_date - f.arrival_date)            AS max_days
FROM {{ ref('fact_deliveries') }} f
JOIN {{ ref('dim_product') }} p ON p.product_key = f.product_key
GROUP BY p.product_id, p.name
ORDER BY avg_days DESC;

-- 3) Factory performance in 2024: average time and share of late deliveries (> 7 days)
SELECT fa.name                                          AS factory,
       fa.location,
       COUNT(*)                                         AS deliveries,
       ROUND(AVG(f.delivery_date - f.arrival_date), 1)  AS avg_days,
       COUNT(*) FILTER (WHERE f.delivery_date - f.arrival_date > 7) AS late,
       ROUND(100.0 * COUNT(*) FILTER (WHERE f.delivery_date - f.arrival_date > 7) / COUNT(*), 1) AS late_pct
FROM {{ ref('fact_deliveries') }} f
JOIN {{ ref('dim_factory') }} fa ON fa.factory_key = f.factory_key
WHERE f.delivery_date BETWEEN '2024-01-01' AND '2024-12-31'
GROUP BY fa.name, fa.location
ORDER BY late_pct DESC, avg_days DESC;

-- 4) Factory x product x destination: slowest combinations (only deliveries taking > 7 days)
SELECT fa.name                                          AS factory,
       p.name                                           AS product,
       c.address                                        AS to_location,
       COUNT(*)                                         AS deliveries,
       ROUND(AVG(f.delivery_date - f.arrival_date), 1)  AS avg_days
FROM {{ ref('fact_deliveries') }} f
JOIN {{ ref('dim_factory') }} fa ON fa.factory_key = f.factory_key
JOIN {{ ref('dim_product') }} p  ON p.product_key  = f.product_key
JOIN {{ ref('dim_client') }}  c  ON c.client_key   = f.client_key
WHERE f.delivery_date - f.arrival_date > 7
GROUP BY fa.name, p.name, c.address
ORDER BY avg_days DESC;
