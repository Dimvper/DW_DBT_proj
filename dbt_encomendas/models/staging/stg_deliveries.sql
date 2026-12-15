select
    delivery_id::bigint             as delivery_id,
    product_id::bigint              as product_id,
    factory_id::bigint              as factory_id,
    client_id::bigint               as client_id,
    arrival_date,
    delivery_date,
    delivery_date - arrival_date    as delivery_days,
    quantity
from {{ ref('raw_deliveries') }}
