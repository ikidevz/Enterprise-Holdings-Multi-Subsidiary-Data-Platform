{{ config(unique_key='link_hk', incremental_strategy='append', tags=['integration']) }}

with billing as (
    select subsidiary_code, account_ref, billing_business_key from {{ ref('stg_sub_f_energy_billing') }}
    union all
    select subsidiary_code, account_ref, billing_business_key from {{ ref('stg_sub_g_water_billing') }}
    union all
    select subsidiary_code, account_ref, billing_business_key from {{ ref('stg_sub_h_telco_usage') }}
)
select distinct
    {{ dbt_utils.generate_surrogate_key(['acct.billing_account_hk','b.billing_business_key']) }} as link_hk,
    acct.billing_account_hk, b.billing_business_key, current_timestamp() as load_ts
from billing b
join {{ ref('hub_billing_account') }} acct
    on acct.account_bk = b.account_ref and acct.subsidiary_code = b.subsidiary_code
{% if is_incremental() %}
where not exists (
    select 1 from {{ this }} l
    where l.link_hk = {{ dbt_utils.generate_surrogate_key(['acct.billing_account_hk','b.billing_business_key']) }}
)
{% endif %}