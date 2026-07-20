{{ 
    config(
        unique_key=['sales_business_key','order_date'], 
        incremental_strategy='merge',
        tags=['marts']
    ) 
}}
select
    s.sales_business_key, 
    d.date_key,
    s.region, 
    sub.subsidiary_key, 
    sub.subsidiary_code, 
    cust.customer_key, 
    prod.product_service_key,
    s.channel,
    s.category,
    s.qty, 
    s.unit_price,
    s.discount_pct, 
    s.net_sales, 
    s.currency, 
    s.order_date
from {{ ref('stg_sub_a_sales') }} s
join {{ ref('dim_date') }} d on d.calendar_date = s.order_date::date
join {{ ref('dim_subsidiary') }} sub on sub.subsidiary_code = s.subsidiary_code
join {{ ref('dim_customer') }} cust
    on cust.customer_hk = {{ dbt_utils.generate_surrogate_key(['s.subsidiary_code', 's.customer_id']) }}
    and cust.dbt_valid_to is null
join {{ ref('dim_product_service') }} prod
    on prod.subsidiary_code = s.subsidiary_code and prod.product_bk = s.product_sku