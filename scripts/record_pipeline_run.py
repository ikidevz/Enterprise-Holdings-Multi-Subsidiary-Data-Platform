import os
import sys
import snowflake.connector


def main(run_id: str, status: str):
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"), user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"), warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        role=os.getenv("SNOWFLAKE_ROLE"), database="enterprise_holdings_dw",
    )
    cur = conn.cursor()
    cur.execute(f"""
        MERGE INTO control.pipeline_runs AS tgt
        USING (SELECT '{run_id}' AS run_id, '{status}' AS status) AS src
        ON tgt.run_id = src.run_id
        WHEN MATCHED THEN UPDATE SET tgt.status = src.status, tgt.completed_at = CURRENT_TIMESTAMP()
        WHEN NOT MATCHED THEN INSERT (run_id, dag_id, status)
        VALUES (src.run_id, 'multi_subsidiary_enterprise_holdings_dw', src.status)
    """)
    conn.commit()
    cur.close()
    conn.close()


if __name__ == "__main__":
    main(run_id=sys.argv[1], status=sys.argv[2])
