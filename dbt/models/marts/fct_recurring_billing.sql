{{
  config(
    materialized='incremental',
    unique_key=[
        'subsidiary_code',
        'billing_account_key',
        'billing_period',
        'billing_business_key'
    ],
    incremental_strategy='merge',
    tags=['marts']
  )
}}


-- ==========================================================
-- SUB_F Energy
-- ==========================================================

select
    s.billing_business_key,
    s.subsidiary_code,
    ba.billing_account_key,
    s.billing_period,
    s.usage_quantity,
    s.usage_unit,
    s.base_charge,
    s.surcharge_total,
    s.amount_php,
    s.currency,
    s.rate_class as plan_class

from {{ ref('stg_sub_f_energy_billing') }} s

join {{ ref('dim_billing_account') }} ba

on ba.billing_account_hk =
    {{ dbt_utils.generate_surrogate_key([
        's.subsidiary_code',
        's.account_id'
    ]) }}


union all

-- ==========================================================
-- SUB_G Water
-- ==========================================================

select
    s.billing_business_key,
    s.subsidiary_code,
    ba.billing_account_key,
    s.billing_period,
    s.usage_quantity,
    s.usage_unit,
    s.base_charge,
    s.surcharge_total,
    s.amount_php,
    s.currency,
    s.tariff_class as plan_class
from {{ ref('stg_sub_g_water_billing') }} s
join {{ ref('dim_billing_account') }} ba
on ba.billing_account_hk =
    {{ dbt_utils.generate_surrogate_key([
        's.subsidiary_code',
        's.account_id'
    ]) }}


union all

-- ==========================================================
-- SUB_H Telco
-- ==========================================================

select
    s.billing_business_key,
    s.subsidiary_code,
    ba.billing_account_key,
    s.billing_period,
    s.usage_quantity,
    s.usage_unit,
    s.base_charge,
    s.surcharge_total,
    s.amount_php,
    s.currency,
    s.plan_type as plan_class

from {{ ref('stg_sub_h_telco_usage') }} s
join {{ ref('dim_billing_account') }} ba
on ba.billing_account_hk =
    {{ dbt_utils.generate_surrogate_key([
        's.subsidiary_code',
        's.account_id'
    ]) }}