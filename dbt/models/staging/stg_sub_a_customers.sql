{{
  config(
    unique_key='customer_business_key',
    incremental_strategy='merge',
    merge_update_columns=['full_name','email','phone','region','segment','is_active','_loaded_at'],
    tags=['staging','sub_a']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_a_customers') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'customer_id']) }} as customer_business_key,
        _subsidiary_code as subsidiary_code,
        customer_id, full_name, email, phone, region, segment, join_date, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, customer_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1