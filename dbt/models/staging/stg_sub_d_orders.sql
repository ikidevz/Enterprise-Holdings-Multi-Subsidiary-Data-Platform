-- stg_sub_d_orders.sql
{{
  config(
    unique_key='order_business_key',
    incremental_strategy='merge',
    merge_update_columns=['delivered_qty','status','confirmed_del','_loaded_at'],
    tags=['staging', 'sub_d']
  )
}}

with source as (
    select * from {{ source('bronze', 'raw_sub_d_orders') }}
    {% if is_incremental() %}
    where _loaded_at > (select coalesce(max(_loaded_at), '1900-01-01') from {{ this }})
    {% endif %}
),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'order_num']) }} as order_business_key,
        _subsidiary_code as subsidiary_code,
        order_num, order_item, doc_type, sales_org, customer_id, material_id, plant,
        order_date, requested_del, confirmed_del, order_qty, delivered_qty,
        net_price, order_value_php, currency, status, change_date, _loaded_at,
        row_number() over (
            partition by _subsidiary_code, order_num
            order by _loaded_at desc
        ) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1