{{ 
    config(
        unique_key=['subsidiary_code','customer_key','business_date'], 
        incremental_strategy='merge', 
        tags=['marts']
    ) 
}}
select subsidiary_code, customer_key, order_date as business_date, net_sales as revenue_php from {{ ref('fct_sales') }}
union all
select subsidiary_code, customer_key, ship_date as business_date, total_revenue as revenue_php from {{ ref('fct_shipments') }}
union all
select subsidiary_code, customer_key, last_updated as business_date, outstanding_balance as revenue_php from {{ ref('fct_loans') }}
union all
select subsidiary_code, customer_key, order_date as business_date, order_value_php as revenue_php from {{ ref('fct_orders') }}
union all
select subsidiary_code, customer_key, start_date as business_date, monthly_rent_php as revenue_php from {{ ref('fct_leases') }}
union all
select subsidiary_code, null as customer_key, billing_period as business_date, amount_php as revenue_php from {{ ref('fct_recurring_billing') }}
union all
select subsidiary_code, customer_key, checkin_date as business_date, rate_php * nights as revenue_php from {{ ref('fct_hotel_bookings') }}
union all
select subsidiary_code, customer_key, issue_date as business_date, premium_php as revenue_php from {{ ref('fct_insurance_policies') }}