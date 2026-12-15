select
    client_id::bigint   as client_id,
    trim(name)          as name,
    trim(address)       as address,
    nif,
    updated_at
from {{ ref('raw_clients') }}
