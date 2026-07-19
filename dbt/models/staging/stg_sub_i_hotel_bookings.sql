-- stg_sub_i_hotel_bookings.sql
{{
  config(
    unique_key='booking_business_key',
    incremental_strategy='merge',
    merge_update_columns=['occupancy_status','checkout_date','_loaded_at'],
    tags=['staging', 'sub_i']
  )
}}

with source as (
    select * from {{ source('bronze', 'raw_sub_i_hotel_bookings') }}
    {% if is_incremental() %}
    where _loaded_at > (select coalesce(max(_loaded_at), '1900-01-01') from {{ this }})
    {% endif %}
),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'booking_id']) }} as booking_business_key,
        _subsidiary_code as subsidiary_code,
        booking_id, guest_id, property_code, room_type, checkin_date, checkout_date,
        nights, rate_php, occupancy_status, channel, currency, updated_at, _loaded_at,
        row_number() over (
            partition by _subsidiary_code, booking_id
            order by _loaded_at desc
        ) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1