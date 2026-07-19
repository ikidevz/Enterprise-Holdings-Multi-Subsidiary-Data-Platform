{{ config(unique_key='link_hk', incremental_strategy='append', tags=['integration']) }}

select distinct
    {{ dbt_utils.generate_surrogate_key(['cust.customer_hk','loan.loan_business_key']) }} as link_hk,
    cust.customer_hk, loan.loan_business_key, current_timestamp() as load_ts
from {{ ref('stg_sub_c_loans') }} loan
join {{ ref('hub_customer') }} cust
    on cust.customer_bk = loan.borrower_id and cust.subsidiary_code = loan.subsidiary_code
{% if is_incremental() %}
where not exists (
    select 1 from {{ this }} l
    where l.link_hk = {{ dbt_utils.generate_surrogate_key(['cust.customer_hk','loan.loan_business_key']) }}
)
{% endif %}