import os
import snowflake.connector
from dotenv import load_dotenv

load_dotenv()
SNOWFLAKE_DATABASE = "enterprise_holdings_dw"


def get_conn():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        database=SNOWFLAKE_DATABASE,
    )


def main():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(f"""
        CREATE TABLE IF NOT EXISTS {SNOWFLAKE_DATABASE}.control.ingestion_metadata (
            target_table    VARCHAR,
            subsidiary_code VARCHAR,
            batch_id        VARCHAR,
            row_count       NUMBER,
            recorded_at     TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
            PRIMARY KEY (target_table, batch_id)
        )
    """)

    cur.execute(f"""
        MERGE INTO {SNOWFLAKE_DATABASE}.control.ingestion_metadata AS tgt
        USING (
            SELECT
                target_table, subsidiary_code, _batch_id AS batch_id, count(*) AS row_count
            FROM {SNOWFLAKE_DATABASE}.control.ingestion_config cfg
            JOIN {SNOWFLAKE_DATABASE}.bronze.raw_sub_a_sales b
                ON cfg.target_table = 'raw_sub_a_sales'
            GROUP BY target_table, subsidiary_code, _batch_id
        ) AS src
        ON tgt.target_table = src.target_table AND tgt.batch_id = src.batch_id
        WHEN NOT MATCHED THEN INSERT (target_table, subsidiary_code, batch_id, row_count)
        VALUES (src.target_table, src.subsidiary_code, src.batch_id, src.row_count)
    """)
    # In practice, repeat the MERGE's USING subquery per Bronze table (one JOIN target
    # per table, since each Bronze table has its own _batch_id column) — shown here for
    # raw_sub_a_sales as the representative pattern; loop over FILE_META.keys() for the rest.

    conn.commit()
    cur.close()
    conn.close()
    print("[OK] Metadata ingestion recorded for this batch.")


if __name__ == "__main__":
    main()
