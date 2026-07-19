-- stg_sub_e_tenants.sql
{{
  config(
    unique_key='tenant_business_key',
    incremental_strategy='merge',
    merge_update_columns=['tenant_name','business_type','contact_email','is_active','_loaded_at'],
    tags=['staging', 'sub_e']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_e_tenants') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'tenant_id']) }} as tenant_business_key,
        _subsidiary_code as subsidiary_code,
        tenant_id, tenant_name, business_type, contact_email, contact_phone, region, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, tenant_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1