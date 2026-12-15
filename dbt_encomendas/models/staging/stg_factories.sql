-- Staging: 1:1 with the raw table. Only cleaning (trim, types), no joins or business logic.
select
    factory_id::bigint  as factory_id,
    trim(name)          as name,
    trim(description)   as description,
    trim(location)      as location
from {{ ref('raw_factories') }}
