{{ 
    config(
        unique_key=['shipment_business_key','ship_date'], 
        incremental_strategy='merge',
        tags=['marts']
    ) 
}}
select
    s.shipment_business_key, 
    s.subsidiary_code,
    cust.customer_key, 
    s.service_type, 
    s.ship_date, 
    s.expected_del, 
    s.actual_del,
    s.delay_days, 
    s.weight_kg, 
    s.volume_cbm,
    s.freight_revenue, 
    s.fuel_surcharge,
    s.total_revenue, 
    s.currency
from {{ ref('stg_sub_b_shipments') }} s
join {{ ref('stg_sub_b_clients') }} c 
    on c.client_id = s.client_id and c.subsidiary_code = s.subsidiary_code
join {{ ref('dim_customer') }} cust 
    on cust.customer_hk = {{ dbt_utils.generate_surrogate_key(['s.subsidiary_code', 's.client_id']) }} and cust.dbt_valid_to is null