{{
  config(
    unique_key='sales_business_key',
    incremental_strategy='merge',
    merge_update_columns=['qty','unit_price','discount_pct','net_sales','updated_at','_loaded_at'],
    tags=['staging','sub_a']
  )
}}

with source as (
    select * from {{ source('bronze', 'raw_sub_a_sales') }}
    {% if is_incremental() %}
    where _loaded_at > (select coalesce(max(_loaded_at), '1900-01-01') from {{ this }})
    {% endif %}
),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'order_id']) }} as sales_business_key,
        _subsidiary_code as subsidiary_code,
        order_id, order_date, customer_id, product_sku, channel, category, region,
        qty, unit_price, discount_pct, net_sales, currency, updated_at, _loaded_at,
        row_number() over (
            partition by _subsidiary_code, order_id
            order by _loaded_at desc
        ) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1