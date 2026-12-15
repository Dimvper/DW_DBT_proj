select
    product_id::bigint  as product_id,
    trim(name)          as name,
    trim(description)   as description,
    price_unit,
    updated_at
from {{ ref('raw_products') }}
