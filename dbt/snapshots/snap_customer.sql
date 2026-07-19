-- snapshots/snap_customer.sql
{% snapshot snap_customer %}
{{
  config(
    target_schema='marts',
    unique_key='customer_hk',
    strategy='check',
    check_cols=['customer_name','email','region','segment','industry','employment_type',
                'credit_score','credit_limit_php','business_type','loyalty_tier','occupation','is_active']
  )
}}
select customer_hk, subsidiary_code, customer_name, email, region,
       segment, industry, employment_type, credit_score, credit_limit_php,
       business_type, loyalty_tier, occupation, is_active
from {{ ref('sat_customer_attributes') }}
{% endsnapshot %}