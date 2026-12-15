{{ config(materialized='materialized_view') }}
-- Replaces SQL_mview_db.sql. Grain: one row per (factory, product, client location).
-- dbt refreshes it on every `dbt run`, so no manual REFRESH MATERIALIZED VIEW.
select
    fa.factory_id,
    fa.name                         as factory,
    fa.location                     as from_location,
    p.product_id,
    p.name                          as product,
    c.address                       as to_location,
    count(*)                        as deliveries,
    sum(f.quantity)                 as total_qty,
    round(avg(f.delivery_days), 1)  as avg_days,
    min(f.delivery_days)            as min_days,
    max(f.delivery_days)            as max_days,
    min(f.delivery_date)            as first_delivery,
    max(f.delivery_date)            as last_delivery
from {{ ref('fact_deliveries') }} f
join {{ ref('dim_factory') }} fa on fa.factory_key = f.factory_key
join {{ ref('dim_product') }} p  on p.product_key  = f.product_key
join {{ ref('dim_client') }}  c  on c.client_key   = f.client_key
group by fa.factory_id, fa.name, fa.location, p.product_id, p.name, c.address
