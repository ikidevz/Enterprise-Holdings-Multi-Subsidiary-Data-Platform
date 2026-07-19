
{{ 
    config(
        unique_key=['loan_business_key','last_updated'], 
        incremental_strategy='merge', 
        tags=['marts']
    ) 
}}
select
    cust.customer_key,
    l.*
from {{ ref('stg_sub_c_loans') }} l
join {{ ref('dim_customer') }} cust 
    on cust.customer_hk = {{ dbt_utils.generate_surrogate_key(['l.subsidiary_code', 'l.borrower_id']) }} 
        and cust.dbt_valid_to is null