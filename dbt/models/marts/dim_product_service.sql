{{ 
    config(
        unique_key='product_service_key',
        incremental_strategy='merge',
        tags=['marts']
    ) 
}}

with unioned as (
    -- ==========================================================
    -- SUB_A
    -- ==========================================================
    select
        subsidiary_code,
        product_sku as product_bk,
        category as product_category,
        'SUB_A' as source_subsidiary
    from {{ ref('stg_sub_a_sales') }}
    group by
        subsidiary_code,
        product_sku,
        category

    union all
    -- ==========================================================
    -- SUB_D
    -- ==========================================================
    select
        subsidiary_code,
        material_id as product_bk,
        min(plant) as product_category,
        'SUB_D' as source_subsidiary
    from {{ ref('stg_sub_d_orders') }}
    group by
        subsidiary_code,
        material_id
)

select
    {{ dbt_utils.generate_surrogate_key(['subsidiary_code', 'product_bk']) }}
        as product_service_key,
    subsidiary_code,
    product_bk,
    product_category,
    source_subsidiary
from unioned