-- stg_sub_d_customers.sql
{{
  config(
    unique_key='customer_business_key',
    incremental_strategy='merge',
    merge_update_columns=['company_name','industry','region','credit_limit_php','is_active','_loaded_at'],
    tags=['staging', 'sub_d']
  )
}}

with source as ( select * from {{ source('bronze', 'raw_sub_d_customers') }} ),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'customer_id']) }} as customer_business_key,
        _subsidiary_code as subsidiary_code,
        customer_id, company_name, industry, region, credit_limit_php, payment_terms, is_active, _loaded_at,
        row_number() over (partition by _subsidiary_code, customer_id order by _loaded_at desc) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1