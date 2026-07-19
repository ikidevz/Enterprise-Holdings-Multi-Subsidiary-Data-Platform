-- stg_sub_g_accounts.sql
{{
  config(
    unique_key='account_business_key',
    incremental_strategy='merge',
    merge_update_columns=['account_name','tariff_class','is_active','_loaded_at'],
    tags=['staging', 'sub_g']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_g_accounts') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'account_id']) }} as account_business_key,
        _subsidiary_code as subsidiary_code,
        account_id, account_name, connection_id, region, tariff_class, connection_date, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, account_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1