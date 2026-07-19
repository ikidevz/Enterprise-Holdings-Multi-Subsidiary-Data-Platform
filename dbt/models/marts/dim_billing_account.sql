select
    row_number() over (order by billing_account_hk) as billing_account_key,
    billing_account_hk, subsidiary_code, account_name, region, plan_class, is_active
from {{ ref('sat_billing_account_attributes') }}