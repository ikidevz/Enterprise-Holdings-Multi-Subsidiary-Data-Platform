import random
import pandas as pd
from ikidatagen import IkiDataGenerator

from generator_utils import (
    ensure_dir,
    random_date,
    iso,
    iso_date,
    random_id,
    write_csv,
    PH_REGIONS,
    CURRENCY
)

CHANNELS = ["in-store", "online", "mobile-app"]
CATEGORIES = ["grocery", "apparel", "electronics", "home", "beauty"]
N_SALES = 2000
N_CUSTOMERS = 500

out_dir = ensure_dir("sub_a")


customer_schema = [
    {'label': 'customer_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("CUST")}},
    {'label': 'full_name', 'key_label': 'full_name'},
    {'label': 'email', 'key_label': 'email_address'},
    {'label': 'phone', 'key_label': 'phone', 'options': {'format': "09#########"}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'segment', 'key_label': 'custom_list',
     'options': {'values': ['VIP', 'Regular', 'New', 'At-Risk']}},
    {'label': 'join_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(1500, 30))}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]

customer_payload = IkiDataGenerator(customer_schema).many(N_CUSTOMERS).data
customers_df = pd.DataFrame(customer_payload)
write_csv(customers_df, out_dir / "customers.csv")


sales_schema = [
    {'label': 'order_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("ORD")}},
    {'label': 'order_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(90, 0))}},
    {'label': 'customer_id', 'key_label': 'custom_list',
     'options': {'values': customers_df["customer_id"].tolist()}},
    {'label': 'product_sku', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("SKU")}},
    {'label': 'channel', 'key_label': 'custom_list',
     'options': {'values': CHANNELS}},
    {'label': 'category', 'key_label': 'custom_list',
     'options': {'values': CATEGORIES}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'qty', 'key_label': 'number',
     'options': {'min': 1, 'max': 10}},
    {'label': 'unit_price', 'key_label': 'number',
     'options': {'min': 100, 'max': 5000, "decimals": 2}},
    {'label': 'discount_pct', 'key_label': 'custom_list',
     'options': {'values': [0, 0, 5, 10, 15, 20]}},
    {'label': 'net_sales', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row["unit_price"] * row["qty"] * (1 - row["discount_pct"] / 100), 2)}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'updated_at', 'key_label': 'lambda',
     'options': {'func': lambda: iso(random_date(90, 0))}},
]

sales_payload = IkiDataGenerator(sales_schema).many(N_SALES).data
sales_df = pd.DataFrame(sales_payload)
write_csv(sales_df, out_dir / "sales_transactions.csv")
print("[OK] SUB_A source files generated.")
