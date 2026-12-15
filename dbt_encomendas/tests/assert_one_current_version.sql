-- SCD2 rule: at most one open version (valid_to is null) per business id.
select 'product' as dim, product_id as id from {{ ref('dim_product') }} where valid_to is null group by product_id having count(*) > 1
union all
select 'client', client_id from {{ ref('dim_client') }} where valid_to is null group by client_id having count(*) > 1
