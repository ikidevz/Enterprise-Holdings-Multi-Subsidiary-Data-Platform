import os
import snowflake.connector

SNOWFLAKE_WAREHOUSE = "portfolio_wh"
SNOWFLAKE_DATABASE = "enterprise_holdings_dw"
BRONZE_STAGE = "bronze.stg_bronze_landing"

SNOWFLAKE_SCHEMAS = [
    "bronze", "integration", "marts", "control", "ml"
]

COLUMN_MAP = {
    "raw_sub_a_sales": """
        order_id VARCHAR, order_date DATE, customer_id VARCHAR, product_sku VARCHAR,
        channel VARCHAR, category VARCHAR, region VARCHAR, qty INTEGER,
        unit_price NUMBER(12,2), discount_pct NUMBER(5,2), net_sales NUMBER(15,2),
        currency VARCHAR, updated_at TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_a_customers": """
        customer_id VARCHAR, full_name VARCHAR, email VARCHAR, phone VARCHAR,
        region VARCHAR, segment VARCHAR, join_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_b_shipments": """
        shipment_id VARCHAR, client_id VARCHAR, origin_city VARCHAR, dest_city VARCHAR,
        service_type VARCHAR, ship_date DATE, expected_del DATE,
        actual_del DATE, delay_days INTEGER, weight_kg NUMBER(10,2),
        volume_cbm NUMBER(10,2), freight_revenue NUMBER(15,2), fuel_surcharge NUMBER(15,2),
        total_revenue NUMBER(15,2), currency VARCHAR, modified_ts TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_c_loans": """
        loan_id VARCHAR, borrower_id VARCHAR, loan_type VARCHAR, origination_date DATE,
        maturity_date DATE, term_months INTEGER, principal_amount NUMBER(15,2),
        interest_rate NUMBER(5,2), outstanding_balance NUMBER(15,2),
        monthly_payment NUMBER(15,2), loan_status VARCHAR, days_past_due INTEGER,
        branch_id VARCHAR, currency VARCHAR, last_updated TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_d_orders": """
        order_num VARCHAR, order_item VARCHAR, doc_type VARCHAR, sales_org VARCHAR,
        customer_id VARCHAR, material_id VARCHAR, plant VARCHAR, order_date DATE,
        requested_del DATE, confirmed_del DATE, order_qty INTEGER,
        delivered_qty VARCHAR, net_price NUMBER(12,2), order_value_php NUMBER(15,2),
        currency VARCHAR, status VARCHAR, change_date DATE,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_e_leases": """
        contract_id VARCHAR, property_id VARCHAR, tenant_id VARCHAR, unit_type VARCHAR,
        lease_type VARCHAR, area_sqm NUMBER(10,2), start_date DATE, end_date DATE,
        term_years INTEGER, monthly_rent_php NUMBER(15,2), annual_rent_php NUMBER(15,2),
        security_deposit NUMBER(15,2), rent_escalation_pct NUMBER(5,2),
        status VARCHAR, city VARCHAR,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_f_energy_billing": """
        billing_id VARCHAR, meter_id VARCHAR, account_id VARCHAR, billing_period DATE,
        kwh_consumed NUMBER(12,2), demand_kw NUMBER(10,2), rate_class VARCHAR,
        generation_charge NUMBER(15,2), distribution_charge NUMBER(15,2),
        amount_php NUMBER(15,2), currency VARCHAR, updated_at TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_g_water_billing": """
        billing_id VARCHAR, connection_id VARCHAR, account_id VARCHAR, billing_period DATE,
        cubic_meters_consumed NUMBER(12,2), tariff_class VARCHAR,
        sewerage_charge NUMBER(15,2), environmental_charge NUMBER(15,2),
        amount_php NUMBER(15,2), currency VARCHAR, updated_at TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_h_telco_usage": """
        usage_id VARCHAR, subscriber_id VARCHAR, plan_type VARCHAR, billing_cycle DATE,
        data_used_gb NUMBER(10,2), voice_minutes INTEGER, sms_count INTEGER,
        overage_charge NUMBER(15,2), amount_php NUMBER(15,2), currency VARCHAR,
        updated_at TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_i_hotel_bookings": """
        booking_id VARCHAR, guest_id VARCHAR, property_code VARCHAR, room_type VARCHAR,
        checkin_date DATE, checkout_date DATE, nights INTEGER,
        rate_php NUMBER(15,2), occupancy_status VARCHAR, channel VARCHAR,
        currency VARCHAR, updated_at TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_j_insurance_policies": """
        policy_id VARCHAR, policyholder_id VARCHAR, product_line VARCHAR,
        sum_insured_php NUMBER(15,2), premium_php NUMBER(15,2), policy_status VARCHAR,
        issue_date DATE, expiry_date DATE, claims_ytd_php NUMBER(15,2),
        currency VARCHAR, updated_at TIMESTAMP_NTZ,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",


    "raw_sub_b_clients": """
        client_id VARCHAR, company_name VARCHAR, industry VARCHAR, region VARCHAR,
        contact_email VARCHAR, onboarded_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_c_borrowers": """
        borrower_id VARCHAR, full_name VARCHAR, email VARCHAR, phone VARCHAR, region VARCHAR,
        employment_type VARCHAR, credit_score INTEGER, join_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_d_customers": """
        customer_id VARCHAR, company_name VARCHAR, industry VARCHAR, region VARCHAR,
        credit_limit_php NUMBER(15,2), payment_terms VARCHAR, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_e_tenants": """
        tenant_id VARCHAR, tenant_name VARCHAR, business_type VARCHAR, contact_email VARCHAR,
        contact_phone VARCHAR, region VARCHAR, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_f_accounts": """
        account_id VARCHAR, account_name VARCHAR, meter_id VARCHAR, region VARCHAR,
        rate_class VARCHAR, connection_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_g_accounts": """
        account_id VARCHAR, account_name VARCHAR, connection_id VARCHAR, region VARCHAR,
        tariff_class VARCHAR, connection_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_h_subscribers": """
        subscriber_id VARCHAR, full_name VARCHAR, email VARCHAR, phone VARCHAR, region VARCHAR,
        plan_type VARCHAR, activation_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_i_guests": """
        guest_id VARCHAR, full_name VARCHAR, email VARCHAR, phone VARCHAR, region VARCHAR,
        loyalty_tier VARCHAR, join_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",

    "raw_sub_j_policyholders": """
        policyholder_id VARCHAR, full_name VARCHAR, email VARCHAR, phone VARCHAR, region VARCHAR,
        occupation VARCHAR, join_date DATE, is_active BOOLEAN,
        _subsidiary_code VARCHAR, _batch_id VARCHAR, _loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()""",
}

# (subsidiary_code, source_schema, source_table, target_table, load_strategy, incremental_column, primary_key)
INGESTION_CONFIG_ROWS = [
    ("SUB_A", "sub_a_pos",      "sales_transactions",
     "raw_sub_a_sales",              "INCREMENTAL", "updated_at",  "order_id"),
    ("SUB_A", "sub_a_pos",      "customers",           "raw_sub_a_customers",
     "FULL",        None,          "customer_id"),
    ("SUB_B", "sub_b_tms",      "clients",             "raw_sub_b_clients",
     "FULL",        None,          "client_id"),
    ("SUB_B", "sub_b_tms",      "shipments",           "raw_sub_b_shipments",
     "INCREMENTAL", "modified_ts", "shipment_id"),
    ("SUB_C", "sub_c_core",     "borrowers",           "raw_sub_c_borrowers",
     "FULL",        None,          "borrower_id"),
    ("SUB_C", "sub_c_core",     "loan_accounts",       "raw_sub_c_loans",
     "INCREMENTAL", "last_updated", "loan_id"),
    ("SUB_D", "sub_d_sap",      "customers",           "raw_sub_d_customers",
     "FULL",        None,          "customer_id"),
    ("SUB_D", "sub_d_sap",      "sales_orders",        "raw_sub_d_orders",
     "INCREMENTAL", "change_date", "order_num"),
    ("SUB_E", "sub_e_pms",      "tenants",             "raw_sub_e_tenants",
     "FULL",        None,          "tenant_id"),
    ("SUB_E", "sub_e_pms",      "lease_contracts",     "raw_sub_e_leases",
     "FULL",        None,          "contract_id"),
    ("SUB_F", "sub_f_energy",   "accounts",            "raw_sub_f_accounts",
     "FULL",        None,          "account_id"),
    ("SUB_F", "sub_f_energy",   "energy_billing",
     "raw_sub_f_energy_billing",     "INCREMENTAL", "updated_at",  "billing_id"),
    ("SUB_G", "sub_g_water",    "accounts",            "raw_sub_g_accounts",
     "FULL",        None,          "account_id"),
    ("SUB_G", "sub_g_water",    "water_billing",
     "raw_sub_g_water_billing",      "INCREMENTAL", "updated_at",  "billing_id"),
    ("SUB_H", "sub_h_telco",    "subscribers",         "raw_sub_h_subscribers",
     "FULL",        None,          "subscriber_id"),
    ("SUB_H", "sub_h_telco",    "telco_usage",
     "raw_sub_h_telco_usage",        "INCREMENTAL", "updated_at",  "usage_id"),
    ("SUB_I", "sub_i_hotel",    "guests",              "raw_sub_i_guests",
     "FULL",        None,          "guest_id"),
    ("SUB_I", "sub_i_hotel",    "hotel_bookings",
     "raw_sub_i_hotel_bookings",     "INCREMENTAL", "updated_at",  "booking_id"),
    ("SUB_J", "sub_j_insurance", "policyholders",       "raw_sub_j_policyholders",
     "FULL",        None,          "policyholder_id"),
    ("SUB_J", "sub_j_insurance", "insurance_policies",
     "raw_sub_j_insurance_policies", "INCREMENTAL", "updated_at",  "policy_id"),
]


def get_conn():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        role=os.getenv("SNOWFLAKE_ROLE"),
    )


def main():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(f"""
        CREATE WAREHOUSE IF NOT EXISTS {SNOWFLAKE_WAREHOUSE}
            WAREHOUSE_SIZE = 'X-SMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE
            COMMENT = 'Shared warehouse for enterprise data platform'
    """)
    print(f"[OK] Warehouse {SNOWFLAKE_WAREHOUSE} ensured.")

    cur.execute(f"CREATE DATABASE IF NOT EXISTS {SNOWFLAKE_DATABASE}")
    cur.execute(f"USE DATABASE {SNOWFLAKE_DATABASE}")
    print(f"[OK] Database {SNOWFLAKE_DATABASE} ensured.")

    for schema in SNOWFLAKE_SCHEMAS:
        cur.execute(
            f"CREATE SCHEMA IF NOT EXISTS {SNOWFLAKE_DATABASE}.{schema}")
        print(f"[OK] Schema {SNOWFLAKE_DATABASE}.{schema} ensured.")

    cur.execute(f"""
        CREATE STAGE IF NOT EXISTS {SNOWFLAKE_DATABASE}.{BRONZE_STAGE}
            COMMENT = 'Single shared landing stage for all subsidiary CSV ingestion, path-prefixed per subsidiary'
    """)
    print(f"[OK] Stage {SNOWFLAKE_DATABASE}.{BRONZE_STAGE} ensured.")

    for table, columns in COLUMN_MAP.items():
        cur.execute(
            f"CREATE TABLE IF NOT EXISTS {SNOWFLAKE_DATABASE}.bronze.{table} ({columns})")
        print(f"[OK] Table {SNOWFLAKE_DATABASE}.bronze.{table} ensured.")

    cur.execute(f"""
        CREATE TABLE IF NOT EXISTS {SNOWFLAKE_DATABASE}.control.ingestion_config (
            config_id           INTEGER AUTOINCREMENT PRIMARY KEY,
            subsidiary_code     VARCHAR,
            source_schema       VARCHAR,
            source_table        VARCHAR,
            target_schema       VARCHAR DEFAULT 'bronze',
            target_table        VARCHAR,
            load_strategy       VARCHAR,
            incremental_column  VARCHAR,
            primary_key_column  VARCHAR,
            active              BOOLEAN DEFAULT TRUE,
            last_loaded_at      TIMESTAMP_NTZ
        )
    """)
    print(f"[OK] Table {SNOWFLAKE_DATABASE}.control.ingestion_config ensured.")

    values_sql = ",\n            ".join(
        "('{}','{}','{}','bronze','{}','{}',{},{},TRUE)".format(
            sub, schema, src_tbl, tgt_tbl, strategy,
            f"'{incr}'" if incr else "NULL",
            f"'{pk}'" if pk else "NULL",
        )
        for sub, schema, src_tbl, tgt_tbl, strategy, incr, pk in INGESTION_CONFIG_ROWS
    )

    cur.execute(f"""
        MERGE INTO {SNOWFLAKE_DATABASE}.control.ingestion_config AS tgt
        USING (
            SELECT * FROM VALUES {values_sql}
            AS src (subsidiary_code, source_schema, source_table, target_schema,
                    target_table, load_strategy, incremental_column, primary_key_column, active)
        ) AS src
        ON  tgt.subsidiary_code = src.subsidiary_code
        AND tgt.source_table    = src.source_table
        WHEN NOT MATCHED THEN INSERT (
            subsidiary_code, source_schema, source_table, target_schema, target_table,
            load_strategy, incremental_column, primary_key_column, active, last_loaded_at
        ) VALUES (
            src.subsidiary_code, src.source_schema, src.source_table, src.target_schema,
            src.target_table, src.load_strategy, src.incremental_column,
            src.primary_key_column, src.active, NULL
        )
    """)
    print("[OK] ingestion_config seeded for 10 subsidiaries (MERGE — no duplicates).")

    conn.commit()
    cur.close()
    conn.close()
    print("[OK] Snowflake init complete — 10 subsidiaries provisioned.")


if __name__ == "__main__":
    main()
