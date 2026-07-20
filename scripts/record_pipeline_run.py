import os
import sys
import snowflake.connector

SNOWFLAKE_DATABASE = "enterprise_holdings_dw"
DAG_ID = "multi_subsidiary_enterprise_holdings_dw"


def main(run_id: str, status: str):
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"), user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"), warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        role=os.getenv("SNOWFLAKE_ROLE"), database=SNOWFLAKE_DATABASE,
    )
    cur = conn.cursor()

    cur.execute(f"""
        CREATE TABLE IF NOT EXISTS {SNOWFLAKE_DATABASE}.control.pipeline_runs (
            run_id       VARCHAR,
            dag_id       VARCHAR,
            status       VARCHAR,
            completed_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
            PRIMARY KEY (run_id)
        );
    """)

    cur.execute(f"""
        MERGE INTO {SNOWFLAKE_DATABASE}.control.pipeline_runs AS tgt
        USING (SELECT %(run_id)s AS run_id, %(status)s AS status) AS src
        ON tgt.run_id = src.run_id
        WHEN MATCHED THEN UPDATE SET tgt.status = src.status, tgt.completed_at = CURRENT_TIMESTAMP()
        WHEN NOT MATCHED THEN INSERT (run_id, dag_id, status)
        VALUES (src.run_id, %(dag_id)s, src.status)
    """, {"run_id": run_id, "status": status, "dag_id": DAG_ID})

    conn.commit()
    cur.close()
    conn.close()


if __name__ == "__main__":
    main(run_id=sys.argv[1], status=sys.argv[2])
