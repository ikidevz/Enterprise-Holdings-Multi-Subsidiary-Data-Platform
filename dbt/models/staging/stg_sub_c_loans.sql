{{
  config(
    unique_key='loan_business_key',
    incremental_strategy='merge',
    merge_update_columns=['outstanding_balance','loan_status','days_past_due','_loaded_at'],
    tags=['staging', 'sub_c']
  )
}}

with source as (
    select * from {{ source('bronze', 'raw_sub_c_loans') }}
    {% if is_incremental() %}
    where _loaded_at > (select coalesce(max(_loaded_at), '1900-01-01') from {{ this }})
    {% endif %}
),
dedup as (
    select
        {{ dbt_utils.generate_surrogate_key(['_subsidiary_code', 'loan_id']) }} as loan_business_key,
        _subsidiary_code as subsidiary_code,
        loan_id, borrower_id, loan_type, origination_date, maturity_date, term_months,
        principal_amount, interest_rate, outstanding_balance, monthly_payment,
        loan_status, days_past_due, branch_id, currency, last_updated, _loaded_at,
        row_number() over (
            partition by _subsidiary_code, loan_id
            order by _loaded_at desc
        ) as rn
    from source
)
select * exclude(rn) from dedup where rn = 1