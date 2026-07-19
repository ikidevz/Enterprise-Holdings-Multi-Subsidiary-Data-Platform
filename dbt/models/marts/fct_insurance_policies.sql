{{ 
    config(
        unique_key=['policy_id','issue_date'], 
        incremental_strategy='merge', 
        tags=['marts']
    ) 
}}
select
    p.policy_id, 
    p.subsidiary_code, 
    cust.customer_key, 
    p.product_line, 
    p.sum_insured_php, 
    p.premium_php,
    p.policy_status, 
    p.issue_date, 
    p.expiry_date, 
    p.claims_ytd_php, 
    p.currency
from {{ ref('stg_sub_j_insurance_policies') }} p
join {{ ref('dim_customer') }} cust 
    on cust.customer_hk = {{ dbt_utils.generate_surrogate_key(['p.subsidiary_code', 'p.policyholder_id']) }} 
        and cust.dbt_valid_to is null