import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_I")
st.set_page_config(
    page_title="🏨 Enterprise Hotels & Resorts — SUB_I", layout="wide")
st.header("🏨 Enterprise Hotels & Resorts — SUB_I")

kpis = run_query("""
    select count(*) as bookings, avg(rate_php) as adr,
           sum(rate_php * nights) as total_revenue,
           avg(nights) as avg_los,
           sum(case when occupancy_status = 'cancelled' then 1 else 0 end) * 100.0 / count(*) as cancellation_pct
    from marts.fct_hotel_bookings
    where date_trunc('month', checkin_date) = date_trunc('month', current_date())
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Bookings (MTD)", f"{kpis['bookings'][0]:,.0f}")
c2.metric("ADR", f"₱{kpis['adr'][0]:,.2f}")
c3.metric("Revenue (MTD)", f"₱{kpis['total_revenue'][0]:,.0f}")
c4.metric("Avg Length of Stay", f"{kpis['avg_los'][0]:.1f} nights")
c5.metric("Cancellation Rate", f"{kpis['cancellation_pct'][0]:.1f}%")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Bookings by Channel")
    by_channel = run_query(
        "select channel, count(*) as bookings from marts.fct_hotel_bookings group by 1")
    st.plotly_chart(px.pie(by_channel, names="channel",
                    values="bookings", hole=0.4), use_container_width=True)
with right:
    section_header("Revenue by Property")
    by_property = run_query(
        "select property_code, sum(rate_php * nights) as revenue from marts.fct_hotel_bookings group by 1 order by 2 desc")
    st.plotly_chart(px.bar(by_property, x="property_code", y="revenue",
                    color="property_code"), use_container_width=True)

section_header("Bookings Trend")
trend = run_query(
    "select checkin_date::date as checkin_day, count(*) as bookings from marts.fct_hotel_bookings group by 1 order by 1")
st.plotly_chart(px.line(trend, x="checkin_day", y="bookings"),
                use_container_width=True)

section_header("Revenue by Guest Loyalty Tier",
               "Resolvable now that fct_hotel_bookings carries a real customer_key")
by_tier = run_query("""
    select c.loyalty_tier, sum(b.rate_php * b.nights) as revenue
    from marts.fct_hotel_bookings b
    join marts.dim_customer c on c.customer_key = b.customer_key
    group by 1 order by 2 desc
""")
st.plotly_chart(px.bar(by_tier, x="loyalty_tier", y="revenue",
                color="loyalty_tier"), use_container_width=True)

section_header("30-Day Booking Forecast",
               "From the hotel demand forecasting notebook (§10 of the DS Blueprint)")
forecast = run_query("""
    select forecast_date, forecast_value from ml.demand_forecast
    where subsidiary_code = 'SUB_I' and metric_name = 'bookings'
    order by forecast_date
""")
st.plotly_chart(px.line(forecast, x="forecast_date",
                y="forecast_value"), use_container_width=True)

section_header("Booking Drill-Down")
drill = run_query(
    "select * from marts.fct_hotel_bookings order by checkin_date desc limit 1000")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_i_hotel_bookings_detail.csv")
