{{ 
    config(
        unique_key=['subsidiary_code','year_month'], 
        incremental_strategy='merge', 
        tags=['marts']
    ) 
}}

select
    subsidiary_code,
    date_trunc('month', business_date)::date as year_month,
    sum(revenue_php) as revenue_php,
    count(distinct customer_key) as active_customers,
    count(*) as transaction_count
from {{ ref('fct_group_consolidated') }}
group by 1, 2