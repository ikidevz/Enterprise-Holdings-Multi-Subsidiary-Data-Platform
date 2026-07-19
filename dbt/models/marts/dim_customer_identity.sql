{{ config(materialized='table', tags=['marts']) }}

with emailed_customers as (
    select customer_key, customer_hk, subsidiary_code, lower(trim(email)) as email_key
    from {{ ref('dim_customer') }}
    where email is not null and dbt_valid_to is null
),
identity_groups as (
    select
        email_key,
        min(customer_key) as customer_identity_key,  -- deterministic: lowest customer_key in the matched group
        count(distinct subsidiary_code) as sectors_matched,
        array_agg(distinct subsidiary_code) as matched_subsidiaries
    from emailed_customers
    group by email_key
)
select
    ec.customer_key,
    ig.customer_identity_key,
    ig.email_key,
    ig.sectors_matched,
    ig.matched_subsidiaries,
    (ig.sectors_matched > 1) as is_cross_subsidiary_match
from emailed_customers ec
join identity_groups ig on ig.email_key = ec.email_key