-- One row per client version (SCD2), built from the snapshot.
select
    dbt_scd_id            as client_key,
    client_id,
    name,
    address,
    nif,
    dbt_valid_from::date  as valid_from,
    dbt_valid_to::date    as valid_to
from {{ ref('snap_client') }}
