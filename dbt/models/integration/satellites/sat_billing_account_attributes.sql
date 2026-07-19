{{ config(unique_key='billing_account_hk', incremental_strategy='append', tags=['integration']) }}

with unioned as (
    select subsidiary_code, account_id as account_bk, account_name, region, rate_class as plan_class, is_active
    from {{ ref('stg_sub_f_accounts') }}
    union all
    select subsidiary_code, account_id as account_bk, account_name, region, tariff_class as plan_class, is_active
    from {{ ref('stg_sub_g_accounts') }}
    union all
    select subsidiary_code, subscriber_id as account_bk, full_name as account_name, region, plan_type as plan_class, is_active
    from {{ ref('stg_sub_h_subscribers') }}
),
src as (
    select
        {{ dbt_utils.generate_surrogate_key(['subsidiary_code', 'account_bk']) }} as billing_account_hk,
        {{ dbt_utils.generate_surrogate_key(['account_name','region','plan_class','is_active']) }} as hash_diff,
        subsidiary_code, account_name, region, plan_class, is_active, current_timestamp() as load_ts
    from unioned
)
select s.* from src s
{% if is_incremental() %}
left join (
    select billing_account_hk, hash_diff from {{ this }}
    qualify row_number() over (partition by billing_account_hk order by load_ts desc) = 1
) latest on s.billing_account_hk = latest.billing_account_hk
where latest.hash_diff is null or latest.hash_diff != s.hash_diff
{% endif %}