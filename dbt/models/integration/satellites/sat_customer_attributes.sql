{{ 
    config(
        unique_key='customer_hk', 
        incremental_strategy='append', 
        tags=['integration']
    ) 
}}

with unioned as (
    select subsidiary_code, customer_id as customer_bk, full_name as customer_name, email, region,
           segment, null as industry, null as employment_type, null as credit_score,
           null as credit_limit_php,
           null as business_type, null as loyalty_tier, null as occupation, is_active
    from {{ ref('stg_sub_a_customers') }}
    union all
    select subsidiary_code, client_id as customer_bk, company_name as customer_name, contact_email as email, region,
           null as segment, industry, null as employment_type, null as credit_score,
           null as credit_limit_php,
           null as business_type, null as loyalty_tier, null as occupation, is_active
    from {{ ref('stg_sub_b_clients') }}
    union all
    select subsidiary_code, borrower_id as customer_bk, full_name as customer_name, email, region,
           null as segment, null as industry, employment_type, credit_score,
           null as credit_limit_php,
           null as business_type, null as loyalty_tier, null as occupation, is_active
    from {{ ref('stg_sub_c_borrowers') }}
    union all
    select subsidiary_code, customer_id as customer_bk, company_name as customer_name, null as email, region,
           null as segment, industry, null as employment_type, null as credit_score,
           credit_limit_php,
           null as business_type, null as loyalty_tier, null as occupation, is_active
    from {{ ref('stg_sub_d_customers') }}
    union all
    select subsidiary_code, tenant_id as customer_bk, tenant_name as customer_name, contact_email as email, region,
           null as segment, null as industry, null as employment_type, null as credit_score,
           null as credit_limit_php,
           business_type, null as loyalty_tier, null as occupation, is_active
    from {{ ref('stg_sub_e_tenants') }}
    union all
    select subsidiary_code, guest_id as customer_bk, full_name as customer_name, email, region,
           null as segment, null as industry, null as employment_type, null as credit_score,
           null as credit_limit_php,
           null as business_type, loyalty_tier, null as occupation, is_active
    from {{ ref('stg_sub_i_guests') }}
    union all
    select subsidiary_code, policyholder_id as customer_bk, full_name as customer_name, email, region,
           null as segment, null as industry, null as employment_type, null as credit_score,
           null as credit_limit_php,
           null as business_type, null as loyalty_tier, occupation, is_active
    from {{ ref('stg_sub_j_policyholders') }}
),
src as (
    select
        {{ dbt_utils.generate_surrogate_key(['subsidiary_code', 'customer_bk']) }} as customer_hk,
        {{ dbt_utils.generate_surrogate_key([
            'customer_name',
            'email',
            'region',
            'segment',
            'industry',
            'employment_type',
            'credit_score',
            'credit_limit_php',
            'business_type',
            'loyalty_tier',
            'occupation',
            'is_active'
        ]) }} as hash_diff,

        subsidiary_code,
        customer_bk,

        customer_name,
        email,
        region,
        segment,
        industry,
        employment_type,
        credit_score,
        credit_limit_php,
        business_type,
        loyalty_tier,
        occupation,
        is_active,

        current_timestamp() as load_ts

    from unioned
)
select s.* from src s
{% if is_incremental() %}
left join (
    select customer_hk, hash_diff from {{ this }}
    qualify row_number() over (partition by customer_hk order by load_ts desc) = 1
) latest on s.customer_hk = latest.customer_hk
where latest.hash_diff is null or latest.hash_diff != s.hash_diff
{% endif %}