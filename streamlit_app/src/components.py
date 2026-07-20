import streamlit as st
import pandas as pd
from datetime import date, timedelta


def kpi_card(col, label: str, value, fmt: str = "{}"):
    col.metric(label, fmt.format(value)
               if not isinstance(value, str) else value)


def freshness_caption(run_query_fn):
    ts = run_query_fn("""
        select max(completed_at)::varchar as ts
        from control.pipeline_runs where status = 'success'
    """)
    st.caption(f"Gold last refreshed: {ts['ts'][0]}")


def date_range_sidebar(default_days: int = 90, key_prefix: str = "dr"):
    """
    Standard sidebar date-range filter used by every subsidiary page.
    Returns (start_date, end_date) as date objects.
    """
    st.sidebar.subheader("Filters")
    end = st.sidebar.date_input(
        f"End date", value=date.today(), key=f"{key_prefix}_end")
    start = st.sidebar.date_input(
        f"Start date", value=date.today() - timedelta(days=default_days), key=f"{key_prefix}_start"
    )
    if start > end:
        st.sidebar.error("Start date must be before end date.")
        st.stop()
    return start, end


def download_csv_button(df: pd.DataFrame, filename: str, label: str = "⬇️ Download as CSV"):
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
    )


def section_header(title: str, subtitle: str = None):
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)
