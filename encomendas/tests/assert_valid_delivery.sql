-- Fails for deliveries before arrival or with no quantity.
select *
from {{ ref('fact_deliveries') }}
where delivery_days < 0 or quantity <= 0
