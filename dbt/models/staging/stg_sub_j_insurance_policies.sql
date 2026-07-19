-- stg_sub_j_insurance_policies.sql
{{
  config(
    unique_key='policy_business_key',
    incremental_strategy='merge',
    merge_update_columns=['policy_status','claims_ytd_php','_loaded_at'],
    tags=['staging', 'sub_j']
  )
}}

with source as (
    select * from {{ source('bronze', 'raw_sub_j_insurance_policies') }}
    {% if is_incremental() %}
    where _loaded_at > (select coalesce(max(_loaded_at), '1900-01-01') from {{ this }})
    {% endif %}
),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'policy_id']) }} as policy_business_key,
        _subsidiary_code as subsidiary_code,
        policy_id, policyholder_id, product_line, sum_insured_php, premium_php,
        policy_status, issue_date, expiry_date, claims_ytd_php, currency, updated_at, _loaded_at,
        row_number() over (
            partition by _subsidiary_code, policy_id
            order by _loaded_at desc
        ) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1