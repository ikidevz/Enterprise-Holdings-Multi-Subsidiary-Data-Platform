{{
  config(
    unique_key='client_business_key',
    incremental_strategy='merge',
    merge_update_columns=['company_name','industry','region','contact_email','is_active','_loaded_at'],
    tags=['staging', 'sub_b']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_b_clients') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'client_id']) }} as client_business_key,
        _subsidiary_code as subsidiary_code,
        client_id, company_name, industry, region, contact_email, onboarded_date, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, client_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1