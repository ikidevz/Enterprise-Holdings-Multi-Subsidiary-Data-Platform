{{ config(unique_key='geography_key', incremental_strategy='merge', tags=['marts']) }}

with unioned as (
    select subsidiary_code, region as location_name, 'region' as location_type from {{ ref('stg_sub_a_sales') }} group by 1,2,3
    union all
    select subsidiary_code, origin_city as location_name, 'city' as location_type from {{ ref('stg_sub_b_shipments') }} group by 1,2,3
    union all
    select subsidiary_code, dest_city as location_name, 'city' as location_type from {{ ref('stg_sub_b_shipments') }} group by 1,2,3
    union all
    select subsidiary_code, city as location_name, 'city' as location_type from {{ ref('stg_sub_e_leases') }} group by 1,2,3
    union all
    select subsidiary_code, plant as location_name, 'plant' as location_type from {{ ref('stg_sub_d_orders') }} group by 1,2,3
    union all
    select subsidiary_code, property_code as location_name, 'property' as location_type from {{ ref('stg_sub_i_hotel_bookings') }} group by 1,2,3
),
dedup as (
    select *
    from (
        select *,
               row_number() over (
                   partition by subsidiary_code,
                                location_name,
                                location_type
                   order by location_name
               ) as rn
        from unioned
    )
    where rn = 1
)

select
    {{ dbt_utils.generate_surrogate_key([
        'subsidiary_code',
        'location_name',
        'location_type'
    ]) }} as geography_key,

    subsidiary_code,
    location_name,
    location_type

from dedup