select
    row_number() over (order by customer_hk, dbt_valid_from) as customer_key,
    customer_hk, subsidiary_code, customer_name, email, region,
    segment, industry, employment_type, credit_score, credit_limit_php,
    business_type, loyalty_tier, occupation,
    is_active, dbt_valid_from, dbt_valid_to
from {{ ref('snap_customer') }}