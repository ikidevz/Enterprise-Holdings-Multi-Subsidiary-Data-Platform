{{ config(unique_key='billing_account_hk', incremental_strategy='append', tags=['integration']) }}

with unioned as (
    select subsidiary_code, account_id as account_bk, 'sub_f_energy' as record_source from {{ ref('stg_sub_f_accounts') }}
    union all
    select subsidiary_code, account_id as account_bk, 'sub_g_water' as record_source from {{ ref('stg_sub_g_accounts') }}
    union all
    select subsidiary_code, subscriber_id as account_bk, 'sub_h_telco' as record_source from {{ ref('stg_sub_h_subscribers') }}
)
select distinct
    {{ dbt_utils.generate_surrogate_key(['subsidiary_code', 'account_bk']) }} as billing_account_hk,
    subsidiary_code, account_bk, record_source, current_timestamp() as load_ts
from unioned u
{% if is_incremental() %}
where not exists (
    select 1 from {{ this }} h
    where h.billing_account_hk = {{ dbt_utils.generate_surrogate_key(['u.subsidiary_code', 'u.account_bk']) }}
)
{% endif %}