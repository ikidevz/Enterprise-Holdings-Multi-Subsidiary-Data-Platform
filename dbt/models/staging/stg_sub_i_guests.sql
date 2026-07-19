-- stg_sub_i_guests.sql
{{
  config(
    unique_key='guest_business_key',
    incremental_strategy='merge',
    merge_update_columns=['full_name','email','phone','loyalty_tier','is_active','_loaded_at'],
    tags=['staging', 'sub_i']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_i_guests') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'guest_id']) }} as guest_business_key,
        _subsidiary_code as subsidiary_code,
        guest_id, full_name, email, phone, region, loyalty_tier, join_date, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, guest_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1