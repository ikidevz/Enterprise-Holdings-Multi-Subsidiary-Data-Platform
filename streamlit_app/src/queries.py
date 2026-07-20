Q_GROUP_KPIS = """
    select
        sum(revenue_php)                as group_revenue_mtd,
        count(distinct customer_key)     as active_customers,
        count(distinct subsidiary_code)  as sectors_reporting
    from marts.fct_group_consolidated
    where date_trunc('month', business_date) = date_trunc('month', current_date())
"""

Q_LAST_REFRESH = """
    select max(completed_at)::varchar as last_gold_refresh
    from control.pipeline_runs where status = 'success'
"""

Q_SECTOR_ROLLUP = """
    select g.sector_cluster, sum(f.revenue_php) as revenue_php
    from marts.fct_group_consolidated f
    join marts.dim_group_entity g on g.subsidiary_code = f.subsidiary_code
    where date_trunc('month', f.business_date) = date_trunc('month', current_date())
    group by 1 order by 2 desc
"""

Q_GROUP_TREEMAP = """
    select g.sector_cluster, g.subsidiary_name, f.subsidiary_code,
           sum(f.revenue_php) as revenue_php,
           count(distinct f.customer_key) as customers
    from marts.fct_group_consolidated f
    join marts.dim_group_entity g on g.subsidiary_code = f.subsidiary_code
    group by 1,2,3
"""

Q_GROUP_MONTHLY_TREND = """
    select year_month as month, subsidiary_code, revenue_php
    from marts.fct_group_consolidated_monthly
    order by 1
"""

Q_GROUP_YOY = """
    select subsidiary_code,
           sum(case when business_date >= dateadd('month', -1, current_date()) then revenue_php else 0 end) as this_month,
           sum(case when business_date between dateadd('month', -13, current_date()) and dateadd('month', -12, current_date()) then revenue_php else 0 end) as last_year_month
    from marts.fct_group_consolidated
    group by 1
"""
