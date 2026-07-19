{{ 
    config(
        unique_key='customer_identity_key', 
        incremental_strategy='merge', 
        tags=['marts']
    ) 
}}

with identity_map as (
    select customer_key, customer_identity_key from {{ ref('dim_customer_identity') }}
),
engagement as (
    select
        im.customer_identity_key,
        gc.subsidiary_code,
        gc.business_date,
        gc.revenue_php
    from {{ ref('fct_group_consolidated') }} gc
    join identity_map im on im.customer_key = gc.customer_key
)
select
    customer_identity_key,
    count(distinct subsidiary_code) as sectors_engaged,
    sum(revenue_php) as lifetime_value_php,
    min(business_date) as first_engagement_date,
    max(business_date) as last_engagement_date,
    datediff('day', min(business_date), max(business_date)) as engagement_span_days
from engagement
group by customer_identity_key