import os
import streamlit as st
import snowflake.connector


@st.cache_resource
def get_connection():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        database="enterprise_holdings_dw",
        schema="marts",
    )


@st.cache_data(ttl=600)
def run_query(sql: str, params: tuple = ()):
    conn = get_connection()
    df = conn.cursor().execute(sql, params).fetch_pandas_all()
    df.columns = [c.lower() for c in df.columns]
    return df
