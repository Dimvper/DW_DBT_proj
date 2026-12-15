-- No history for factories (same as SQL_creation_db.sql), so the business id is also the key.
select
    factory_id  as factory_key,
    factory_id,
    name,
    description,
    location
from {{ ref('stg_factories') }}
