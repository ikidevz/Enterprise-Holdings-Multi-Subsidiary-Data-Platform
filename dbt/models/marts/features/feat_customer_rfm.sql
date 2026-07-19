-- models/marts/features/feat_customer_rfm.sql
{{ config(materialized='table', tags=['marts', 'features']) }}

select
    cust.customer_key,
    cust.subsidiary_code,
    count(distinct f.sales_business_key)                    as frequency,
    sum(f.net_sales)                                          as monetary_total,
    datediff('day', max(d.calendar_date), current_date())     as recency_days
from {{ ref('fct_sales') }} f
join {{ ref('dim_customer') }} cust on cust.customer_key = f.customer_key
join {{ ref('dim_date') }} d on d.date_key = f.date_key
group by 1, 2