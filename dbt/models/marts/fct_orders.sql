{{ 
    config(
        unique_key=['order_business_key','order_date'], 
        incremental_strategy='merge',
        tags=['marts']
    ) 
}}
SELECT
    o.order_business_key,
    o.subsidiary_code, 
    cust.customer_key, 
    o.plant, 
    o.order_date, 
    o.order_qty,
    o.delivered_qty,
    o.order_value_php, 
    o.status, 
    o.currency
from {{ ref('stg_sub_d_orders') }} o
join {{ ref('dim_customer') }} cust 
    on cust.customer_hk = {{ dbt_utils.generate_surrogate_key(['o.subsidiary_code', 'o.customer_id']) }} 
        and cust.dbt_valid_to is null