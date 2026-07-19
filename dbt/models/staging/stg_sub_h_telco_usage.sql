{{
  config(
    unique_key='billing_business_key',
    incremental_strategy='merge',
    merge_update_columns=[
        'data_used_gb',
        'overage_charge',
        'amount_php',
        '_loaded_at'
    ],
    tags=['staging', 'sub_h']
  )
}}

with source as (
    select *
    from {{ source('bronze', 'raw_sub_h_telco_usage') }}

    {% if is_incremental() %}
    where _loaded_at >
        (
            select coalesce(max(_loaded_at),'1900-01-01')
            from {{ this }}
        )
    {% endif %}
),

dedup as (
    select
        {{ dbt_utils.generate_surrogate_key([
            '_subsidiary_code',
            'usage_id'
        ]) }} as billing_business_key,
        _subsidiary_code as subsidiary_code,
        usage_id,
        subscriber_id as account_ref,
        subscriber_id as account_id,
        billing_cycle as billing_period,
        data_used_gb as usage_quantity,
        'GB' as usage_unit,
        plan_type,
        0 as base_charge,
        overage_charge as surcharge_total,
        amount_php,
        currency,
        updated_at,
        _loaded_at,
        row_number() over (
            partition by _subsidiary_code, usage_id
            order by _loaded_at desc
        ) as rn

    from source
)

select * exclude(rn)
from dedup
where rn = 1