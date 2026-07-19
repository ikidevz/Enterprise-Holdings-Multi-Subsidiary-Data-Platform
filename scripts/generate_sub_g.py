import random
import pandas as pd
from datetime import timedelta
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

TARIFF_CLASSES = ["residential", "commercial", "industrial", "government"]
N_ACCOUNTS = 700
N_BILLS = 2500

out_dir = ensure_dir("sub_g")

accounts_schema = [
    {'label': 'account_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("ACC")}},
    {'label': 'account_name', 'key_label': 'full_name'},
    {'label': 'connection_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("CONN")}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'tariff_class', 'key_label': 'custom_list',
     'options': {'values': TARIFF_CLASSES}},
    {'label': 'connection_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(2000, 30))}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]
accounts_payload = IkiDataGenerator(accounts_schema).many(N_ACCOUNTS).data
accounts_df = pd.DataFrame(accounts_payload)
write_csv(accounts_df, out_dir / "accounts.csv")


billing_schema = [
    {'label': '_accounts', 'key_label': 'custom_list',
        'options': {'values': accounts_df.to_dict("records")}},
    {'label': 'billing_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("WBILL")}},
    {'label': 'connection_id', 'key_label': 'lambda',
     'options': {'func': lambda row: row['_accounts']['connection_id']}},
    {'label': 'account_id', 'key_label': 'lambda',
     'options': {'func': lambda row: row['_accounts']['account_id']}},
    {'label': '_period', 'key_label': 'lambda',
     'options': {'func': lambda: random_date(365, 0)}},
    {'label': 'billing_period', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row['_period'])}},
    {'label': 'cubic_meters_consumed', 'key_label': 'number',
     'options': {'min': 5, 'max': 500, "decimals": 2}},
    {'label': 'tariff_class', 'key_label': 'lambda',
     'options': {'func': lambda row: row['_accounts']['tariff_class']}},
    {'label': 'sewerage_charge', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row['cubic_meters_consumed'] * random.uniform(15, 25), 2)}},
    {'label': 'environmental_charge', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row['cubic_meters_consumed'] * random.uniform(2, 5), 2)}},
    {'label': 'amount_php', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row['sewerage_charge'] + row['environmental_charge'], 2)}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'updated_at', 'key_label': 'lambda',
     'options': {'func': lambda row: iso(row['_period'])}},

]
billing_payload = IkiDataGenerator(billing_schema).many(N_BILLS).data
billing_df = pd.DataFrame(billing_payload)
billing_df.drop(columns=['_accounts', '_period'], inplace=True)
write_csv(billing_df, out_dir / "water_billing.csv")
print("[OK] SUB_G source files generated.")
