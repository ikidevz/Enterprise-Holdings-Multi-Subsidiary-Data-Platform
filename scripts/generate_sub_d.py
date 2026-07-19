import random
import pandas as pd
from datetime import timedelta
from ikidatagen import IkiDataGenerator

from generator_utils import (
    ensure_dir,
    random_date,
    iso_date,
    random_id,
    write_csv,
    PH_REGIONS,
    CURRENCY
)

INDUSTRIES = ["construction", "automotive",
              "electronics-oem", "agri-processing"]
PAYMENT_TERMS = ["NET30", "NET45", "NET60", "COD"]
PLANTS = [
    # Luzon
    "PLANT-BATANGAS",
    "PLANT-LAGUNA",
    "PLANT-CAVITE",
    "PLANT-BULACAN",
    "PLANT-PAMPANGA",
    "PLANT-TARLAC",
    "PLANT-BATAAN",
    "PLANT-NUEVA-ECIJA",
    "PLANT-LA-UNION",
    "PLANT-ALBAY",

    # Visayas
    "PLANT-ILOILO",
    "PLANT-BACOLOD",
    "PLANT-CEBU",
    "PLANT-MANDAUE",
    "PLANT-LAPU-LAPU",
    "PLANT-TACLOBAN",
    "PLANT-DUMAGUETE",
    "PLANT-TAGBILARAN",
    "PLANT-ROXAS",
    "PLANT-KALIBO",

    # Mindanao
    "PLANT-DAVAO",
    "PLANT-TAGUM",
    "PLANT-PANABO",
    "PLANT-GENERAL-SANTOS",
    "PLANT-CAGAYAN-DE-ORO",
    "PLANT-ILIGAN",
    "PLANT-BUTUAN",
    "PLANT-ZAMBOANGA",
    "PLANT-KORONADAL",
    "PLANT-PAGADIAN",
]
STATUSES = ["Open", "In-Production", "Shipped", "Closed"]
N_CUSTOMERS = 200
N_ORDERS = 1800

out_dir = ensure_dir("sub_d")

customer_schema = [
    {'label': 'customer_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("CUST")}},
    'company_name',
    {'label': 'industry', 'key_label': 'custom_list',
     'options': {'values': INDUSTRIES}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'credit_limit_php', 'key_label': 'number',
     'options': {'min': 200000, 'max': 1000000, "decimals": 2}},
    {'label': 'payment_terms', 'key_label': 'custom_list',
     'options': {'values': PAYMENT_TERMS}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]

customer_payload = IkiDataGenerator(customer_schema).many(N_CUSTOMERS).data
customer_df = pd.DataFrame(customer_payload)
write_csv(customer_df, out_dir / "customers.csv")


orders_schema = [
    {'label': 'order_num', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("SO", 7)}},
    {'label': 'order_item', 'key_label': 'number',
     'options': {'min': 10, 'max': 99}},
    {'label': 'doc_type', 'key_label': 'lambda',
     'options': {'func': lambda: "ZOR"}},
    {'label': 'sales_org', 'key_label': 'lambda',
     'options': {'func': lambda: "SCHI-D1"}},
    {'label': 'customer_id', 'key_label': 'custom_list',
     'options': {'values': customer_df["customer_id"].tolist()}},
    {'label': 'material_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("MAT", 6)}},
    {'label': 'plant', 'key_label': 'custom_list',
     'options': {'values': PLANTS}},
    {'label': '_order_dt', 'key_label': 'lambda',
     'options': {'func': lambda: random_date(180, 1)}},
    {'label': 'order_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_order_dt"])}},
    {'label': '_requested_del', 'key_label': 'lambda',
     'options': {'func': lambda row: row["_order_dt"] + timedelta(days=random.randint(5, 30))}},
    {'label': 'requested_del', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_requested_del"])}},
    {'label': 'confirmed_del', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_requested_del"] + timedelta(days=random.choice([0, 1, 2, -1])))}},
    {'label': 'order_qty', 'key_label': 'number',
     'options': {'min': 10, 'max': 5000}},
    {'label': 'delivered_qty', 'key_label': 'lambda',
     'options': {'func': lambda row: str(int(row["order_qty"] * random.uniform(0.7, 1.0)))}},
    {'label': 'net_price', 'key_label': 'number',
     'options': {'min': 10, 'max': 900, "decimals": 2}},
    {'label': 'order_value_php', 'key_label': 'lambda',
     'options': {'func': lambda row: str(round(row["net_price"] * row["order_qty"], 2))}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'status', 'key_label': 'custom_list',
     'options': {'values': STATUSES}},
    {'label': 'change_date', 'key_label': 'lambda',
     'options': {'func': lambda row: row["order_date"]}},
]

order_payload = IkiDataGenerator(orders_schema).many(N_ORDERS).data
orders_df = pd.DataFrame(order_payload)
orders_df = orders_df.drop(columns=["_order_dt", "_requested_del"])
write_csv(orders_df, out_dir / "sales_orders.csv")
print("[OK] SUB_D source files generated.")
