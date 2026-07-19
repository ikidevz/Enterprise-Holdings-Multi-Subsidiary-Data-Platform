{{ 
    config(
        unique_key=['loan_business_key','snapshot_date'], 
        incremental_strategy='merge', 
        tags=['marts']
    )
}}

select
    loan_business_key,
    current_date() as snapshot_date,
    subsidiary_code,
    customer_key,
    outstanding_balance,
    days_past_due,
    loan_status,
    case
        when days_past_due = 0 then 'current'
        when days_past_due between 1 and 30 then '1-30_days'
        when days_past_due between 31 and 60 then '31-60_days'
        when days_past_due between 61 and 90 then '61-90_days'
        else '90_plus_days'
    end as aging_bucket
from {{ ref('fct_loans') }}
where loan_status != 'written-off'