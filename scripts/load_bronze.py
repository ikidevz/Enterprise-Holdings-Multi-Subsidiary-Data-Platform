import os
from pathlib import Path
from datetime import datetime, timezone

import snowflake.connector
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path("/opt/airflow")
DATA_DIR = PROJECT_ROOT / "data"

SNOWFLAKE_DATABASE = "enterprise_holdings_dw"
BRONZE_STAGE = f"@{SNOWFLAKE_DATABASE}.bronze.stg_bronze_landing"

FILE_META = {
    "raw_sub_a_sales":              ("sub_a/sales_transactions.csv", 13),
    "raw_sub_a_customers":          ("sub_a/customers.csv", 8),
    "raw_sub_b_clients":            ("sub_b/clients.csv", 7),
    "raw_sub_b_shipments":          ("sub_b/shipments.csv", 16),
    "raw_sub_c_borrowers":          ("sub_c/borrowers.csv", 9),
    "raw_sub_c_loans":              ("sub_c/loan_accounts.csv", 15),
    "raw_sub_d_customers":          ("sub_d/customers.csv", 7),
    "raw_sub_d_orders":             ("sub_d/sales_orders.csv", 17),
    "raw_sub_e_tenants":            ("sub_e/tenants.csv", 7),
    "raw_sub_e_leases":             ("sub_e/lease_contracts.csv", 15),
    "raw_sub_f_accounts":           ("sub_f/accounts.csv", 7),
    "raw_sub_f_energy_billing":     ("sub_f/energy_billing.csv", 12),
    "raw_sub_g_accounts":           ("sub_g/accounts.csv", 7),
    "raw_sub_g_water_billing":      ("sub_g/water_billing.csv", 11),
    "raw_sub_h_subscribers":        ("sub_h/subscribers.csv", 8),
    "raw_sub_h_telco_usage":        ("sub_h/telco_usage.csv", 11),
    "raw_sub_i_guests":             ("sub_i/guests.csv", 8),
    "raw_sub_i_hotel_bookings":     ("sub_i/hotel_bookings.csv", 12),
    "raw_sub_j_policyholders":      ("sub_j/policyholders.csv", 8),
    "raw_sub_j_insurance_policies": ("sub_j/insurance_policies.csv", 11),
}

batch_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
conn = snowflake.connector.connect(
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
    role=os.getenv("SNOWFLAKE_ROLE"),
    database=SNOWFLAKE_DATABASE,
)

cur = conn.cursor()
cur.execute(f"USE DATABASE {SNOWFLAKE_DATABASE}")

cur.execute(f"""
    SELECT
        subsidiary_code,
        source_table,
        target_table,
        load_strategy,
        incremental_column,
        primary_key_column
    FROM {SNOWFLAKE_DATABASE}.control.ingestion_config
    WHERE active = TRUE
""")

cols = [c[0].lower() for c in cur.description]
configs = [dict(zip(cols, row)) for row in cur.fetchall()]

staged_files = set()

for cfg in configs:

    table = cfg["target_table"]
    rel_path, csv_cols = FILE_META[table]
    csv_path = DATA_DIR / rel_path
    fq_table = f"{SNOWFLAKE_DATABASE}.bronze.{table}"
    stage_path = f"{BRONZE_STAGE}/{rel_path.rsplit('/', 1)[0]}"
    staged_filename = csv_path.name

    cur.execute(
        f"PUT file://{csv_path.resolve()} {stage_path} "
        "OVERWRITE=TRUE AUTO_COMPRESS=TRUE"
    )
    print(f"[PUT] {csv_path.name} -> {stage_path}")
    select_columns = ",\n            ".join(
        f"${i}" for i in range(1, csv_cols + 1)
    )

    if cfg["load_strategy"] == "FULL":
        cur.execute(f"TRUNCATE TABLE {fq_table}")
        mode = "TRUNCATE+COPY (full snapshot)"
    else:
        mode = "APPEND+COPY (incremental — relies on COPY INTO load-history dedup)"

    cur.execute(f"""
        COPY INTO {fq_table}
        FROM (
            SELECT
                {select_columns},
                '{cfg["subsidiary_code"]}' AS _subsidiary_code,
                '{batch_id}' AS _batch_id,
                CURRENT_TIMESTAMP() AS _loaded_at
            FROM {stage_path}
        )
        FILE_FORMAT = (
            TYPE = CSV
            SKIP_HEADER = 1
            FIELD_OPTIONALLY_ENCLOSED_BY = '"'
            EMPTY_FIELD_AS_NULL = TRUE
            NULL_IF = ('NULL','null','')
            DATE_FORMAT = 'YYYY-MM-DD'
            TIMESTAMP_FORMAT = 'YYYY-MM-DDTHH24:MI:SS'
        )
        PATTERN='.*{staged_filename}\\.gz'
    """)

    result = cur.fetchone()

    print(
        f"[OK] ({mode}) Loaded {result[0] if result else 0} rows -> {fq_table}"
    )

    cur.execute(f"""
        UPDATE {SNOWFLAKE_DATABASE}.control.ingestion_config
        SET last_loaded_at = CURRENT_TIMESTAMP()
        WHERE subsidiary_code = '{cfg["subsidiary_code"]}'
          AND target_table = '{table}'
    """)

    staged_files.add(f"{stage_path}/{staged_filename}.gz")

for staged_file in staged_files:
    cur.execute(f"REMOVE {staged_file}")
    print(f"[REMOVE] {staged_file}")

conn.commit()
cur.close()
conn.close()

print(
    f"\n[DONE] Bronze load complete for all active subsidiaries. batch_id={batch_id}"
)
