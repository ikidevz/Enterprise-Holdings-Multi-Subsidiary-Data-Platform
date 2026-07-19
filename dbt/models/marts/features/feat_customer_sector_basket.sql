-- models/marts/features/feat_customer_sector_basket.sql
{{ config(materialized='table', tags=['marts', 'features']) }}

select
    ci.customer_identity_key as group_customer_key,
    f.subsidiary_code,
    1 as has_engagement
from {{ ref('fct_group_consolidated') }} f
join {{ ref('dim_customer') }} cust on cust.customer_key = f.customer_key
join {{ ref('dim_customer_identity') }} ci on ci.customer_key = cust.customer_key
group by 1, 2