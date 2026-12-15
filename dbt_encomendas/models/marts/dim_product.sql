-- One row per product version (SCD2), built from the snapshot.
select
    dbt_scd_id            as product_key,   -- surrogate key: unique per version
    product_id,                             -- business key: same across versions
    name,
    description,
    price_unit,
    dbt_valid_from::date  as valid_from,
    dbt_valid_to::date    as valid_to       -- null = current version
from {{ ref('snap_product') }}
