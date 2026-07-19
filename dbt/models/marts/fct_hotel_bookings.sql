{{ 
    config(
        unique_key=['booking_id','checkin_date'], 
        incremental_strategy='merge', 
        tags=['marts']
    ) 
}}
select
    b.booking_id, 
    b.subsidiary_code, 
    cust.customer_key, 
    b.property_code, 
    b.room_type, 
    b.checkin_date, 
    b.checkout_date,
    b.nights, 
    b.rate_php, 
    b.occupancy_status, 
    b.channel, 
    b.currency
from {{ ref('stg_sub_i_hotel_bookings') }} b
join {{ ref('dim_customer') }} cust 
    on cust.customer_hk = {{ dbt_utils.generate_surrogate_key(['b.subsidiary_code', 'b.guest_id']) }} 
        and cust.dbt_valid_to is null