-- stg_sub_j_policyholders.sql
{{
  config(
    unique_key='policyholder_business_key',
    incremental_strategy='merge',
    merge_update_columns=['full_name','email','phone','occupation','is_active','_loaded_at'],
    tags=['staging', 'sub_j']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_j_policyholders') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'policyholder_id']) }} as policyholder_business_key,
        _subsidiary_code as subsidiary_code,
        policyholder_id, full_name, email, phone, region, occupation, join_date, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, policyholder_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1