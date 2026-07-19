{{ config(unique_key='customer_hk', incremental_strategy='append', tags=['integration']) }}

with unioned as (
    select subsidiary_code, customer_id as customer_bk, 'sub_a_pos' as record_source from {{ ref('stg_sub_a_customers') }}
    union all
    select subsidiary_code, client_id as customer_bk, 'sub_b_tms' as record_source from {{ ref('stg_sub_b_clients') }}
    union all
    select subsidiary_code, borrower_id as customer_bk, 'sub_c_core' as record_source from {{ ref('stg_sub_c_borrowers') }}
    union all
    select subsidiary_code, customer_id as customer_bk, 'sub_d_sap' as record_source from {{ ref('stg_sub_d_customers') }}
    union all
    select subsidiary_code, tenant_id as customer_bk, 'sub_e_pms' as record_source from {{ ref('stg_sub_e_tenants') }}
    union all
    select subsidiary_code, guest_id as customer_bk, 'sub_i_hotel' as record_source from {{ ref('stg_sub_i_guests') }}
    union all
    select subsidiary_code, policyholder_id as customer_bk, 'sub_j_insurance' as record_source from {{ ref('stg_sub_j_policyholders') }}
)
select distinct
    {{ dbt_utils.generate_surrogate_key(['subsidiary_code', 'customer_bk']) }} as customer_hk,
    subsidiary_code, customer_bk, record_source, current_timestamp() as load_ts
from unioned u
{% if is_incremental() %}
where not exists (
    select 1 from {{ this }} h
    where h.customer_hk = {{ dbt_utils.generate_surrogate_key(['u.subsidiary_code', 'u.customer_bk']) }}
)
{% endif %}