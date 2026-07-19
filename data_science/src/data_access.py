import os

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DATABASE = "enterprise_holdings_dw"
SCHEMA = "marts"


def get_engine():
    return create_engine(
        f"snowflake://{os.getenv('SNOWFLAKE_USER')}:"
        f"{os.getenv('SNOWFLAKE_PASSWORD')}@"
        f"{os.getenv('SNOWFLAKE_ACCOUNT')}/"
        f"{DATABASE}/{SCHEMA}"
        f"?warehouse={os.getenv('SNOWFLAKE_WAREHOUSE')}"
        f"&role={os.getenv('SNOWFLAKE_ROLE')}"
    )


def get_conn():
    """Snowflake Connector connection (used by write_pandas)."""
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        database=DATABASE,
        schema=SCHEMA,
    )


def read_marts(sql: str) -> pd.DataFrame:
    with get_engine().connect() as conn:
        return pd.read_sql(sql, conn)
