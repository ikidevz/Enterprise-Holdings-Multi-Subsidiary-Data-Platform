{{
  config(
    unique_key='billing_business_key',
    incremental_strategy='merge',
    merge_update_columns=[
        'kwh_consumed',
        'demand_kw',
        'amount_php',
        '_loaded_at'
    ],
    tags=['staging', 'sub_f']
  )
}}

with source as (
    select *
    from {{ source('bronze', 'raw_sub_f_energy_billing') }}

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
            'billing_id'
        ]) }} as billing_business_key,
        _subsidiary_code as subsidiary_code,
        billing_id,
        meter_id as account_ref,
        account_id,
        billing_period,
        kwh_consumed as usage_quantity,
        'kWh' as usage_unit,
        rate_class,
        generation_charge as base_charge,
        distribution_charge as surcharge_total,
        amount_php,
        currency,
        updated_at,
        _loaded_at,
        row_number() over (
            partition by _subsidiary_code, billing_id
            order by _loaded_at desc
        ) as rn
    from source
)

select * exclude(rn)
from dedup
where rn = 1