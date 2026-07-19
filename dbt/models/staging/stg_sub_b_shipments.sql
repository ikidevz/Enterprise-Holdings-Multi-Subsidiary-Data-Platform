{{
  config(
    unique_key='shipment_business_key',
    incremental_strategy='merge',
    merge_update_columns=['delay_days','actual_del','freight_revenue','total_revenue','_loaded_at'],
    tags=['staging', 'sub_b']
  )
}}

with source as (
    select * from {{ source('bronze', 'raw_sub_b_shipments') }}
    {% if is_incremental() %}
    where _loaded_at > (select coalesce(max(_loaded_at), '1900-01-01') from {{ this }})
    {% endif %}
),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'shipment_id']) }} as shipment_business_key,
        _subsidiary_code as subsidiary_code,
        shipment_id, client_id, origin_city, dest_city, service_type, ship_date,
        expected_del, actual_del, delay_days, weight_kg, volume_cbm,
        freight_revenue, fuel_surcharge, total_revenue, currency, modified_ts, _loaded_at,
        row_number() over (
            partition by _subsidiary_code, shipment_id
            order by _loaded_at desc
        ) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1