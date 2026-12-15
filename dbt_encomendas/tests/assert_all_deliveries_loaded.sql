-- Fails if a delivery found no valid dimension version (the inner joins would drop it silently).
select r.delivery_id
from {{ ref('stg_deliveries') }} r
left join {{ ref('fact_deliveries') }} f using (delivery_id)
where f.delivery_id is null
