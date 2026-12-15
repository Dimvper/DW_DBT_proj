-- Point-in-time join: each delivery gets the product/client version valid on its delivery_date.
select
    d.delivery_id,
    p.product_key,
    f.factory_key,
    c.client_key,
    d.arrival_date,
    d.delivery_date,
    d.delivery_days,
    d.quantity
from {{ ref('stg_deliveries') }} d
join {{ ref('dim_product') }} p
  on p.product_id = d.product_id
 and d.delivery_date >= p.valid_from
 and (p.valid_to is null or d.delivery_date < p.valid_to)
join {{ ref('dim_client') }} c
  on c.client_id = d.client_id
 and d.delivery_date >= c.valid_from
 and (c.valid_to is null or d.delivery_date < c.valid_to)
join {{ ref('dim_factory') }} f
  on f.factory_id = d.factory_id
