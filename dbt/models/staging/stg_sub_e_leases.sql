{{
    config(
        unique_key='lease_business_key',
        incremental_strategy='merge',
        merge_update_columns=[
            'property_id',
            'tenant_id',
            'unit_type',
            'lease_type',
            'area_sqm',
            'start_date',
            'end_date',
            'term_years',
            'monthly_rent_php',
            'annual_rent_php',
            'security_deposit',
            'rent_escalation_pct',
            'status',
            'city',
            '_batch_id',
            '_loaded_at'
        ],
        tags=['staging', 'sub_e']
    )
}}

with source as (
    select * from {{ source('bronze', 'raw_sub_e_leases') }}
),
dedup as (
    select
        {{
            dbt_utils.generate_surrogate_key([
                '_subsidiary_code',
                'contract_id'
            ])
        }} as lease_business_key,
        _subsidiary_code as subsidiary_code,
        contract_id,
        property_id,
        tenant_id,
        unit_type,
        lease_type,
        area_sqm,
        start_date,
        end_date,
        term_years,
        monthly_rent_php,
        annual_rent_php,
        security_deposit,
        rent_escalation_pct,
        status,
        city,
        _batch_id,
        _loaded_at,
        row_number() over (
            partition by _subsidiary_code, contract_id
            order by _loaded_at desc
        ) as rn
    from source
)

select
    lease_business_key,
    subsidiary_code,
    contract_id,
    property_id,
    tenant_id,
    unit_type,
    lease_type,
    area_sqm,
    start_date,
    end_date,
    term_years,
    monthly_rent_php,
    annual_rent_php,
    security_deposit,
    rent_escalation_pct,
    status,
    city,
    _batch_id,
    _loaded_at
from dedup
where rn = 1