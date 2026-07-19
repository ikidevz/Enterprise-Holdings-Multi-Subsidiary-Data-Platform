{{ config(materialized='table', tags=['marts']) }}

with date_spine as (
    {{ dbt_utils.date_spine(
        datepart="day",
        start_date="cast('2023-01-01' as date)",
        end_date="dateadd(year, 2, current_date())"
    ) }}
)
select
    row_number() over (order by date_day)      as date_key,
    date_day                                    as calendar_date,
    year(date_day)                              as year,
    quarter(date_day)                           as quarter,
    month(date_day)                             as month,
    monthname(date_day)                         as month_name,
    day(date_day)                               as day_of_month,
    dayname(date_day)                           as day_name,
    weekofyear(date_day)                        as week_of_year,
    case when dayofweek(date_day) in (0,6) then true else false end as is_weekend
from date_spine