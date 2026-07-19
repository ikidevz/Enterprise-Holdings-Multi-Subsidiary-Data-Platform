{{
  config(
    unique_key='borrower_business_key',
    incremental_strategy='merge',
    merge_update_columns=['full_name','email','phone','region','credit_score','is_active','_loaded_at'],
    tags=['staging', 'sub_c']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_c_borrowers') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'borrower_id']) }} as borrower_business_key,
        _subsidiary_code as subsidiary_code,
        borrower_id, full_name, email, phone, region, employment_type, credit_score, join_date, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, borrower_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1