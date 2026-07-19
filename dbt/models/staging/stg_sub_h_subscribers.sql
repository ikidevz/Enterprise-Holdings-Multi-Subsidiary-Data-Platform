-- stg_sub_h_subscribers.sql
{{
  config(
    unique_key='subscriber_business_key',
    incremental_strategy='merge',
    merge_update_columns=['full_name','email','phone','plan_type','is_active','_loaded_at'],
    tags=['staging', 'sub_h']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_h_subscribers') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'subscriber_id']) }} as subscriber_business_key,
        _subsidiary_code as subsidiary_code,
        subscriber_id, full_name, email, phone, region, plan_type, activation_date, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, subscriber_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1