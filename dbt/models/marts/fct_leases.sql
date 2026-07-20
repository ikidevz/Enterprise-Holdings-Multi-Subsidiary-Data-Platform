{{ 
    config(
        unique_key=['lease_business_key','start_date'], 
        incremental_strategy='merge', 
        tags=['marts']
    ) 
}}
select
    l.lease_business_key, 
    l.subsidiary_code, 
    cust.customer_key, 
    l.property_id, 
    l.unit_type, 
    l.lease_type,
    l.area_sqm,
    l.start_date, 
    l.end_date,
    l.term_years,
    l.monthly_rent_php, 
    l.annual_rent_php,
    l.security_deposit,
    l.rent_escalation_pct,
    l.status,
    l.city
from {{ ref('stg_sub_e_leases') }} l
join {{ ref('dim_customer') }} cust 
    on cust.customer_hk = {{ dbt_utils.generate_surrogate_key(['l.subsidiary_code', 'l.tenant_id']) }} 
        and cust.dbt_valid_to is null