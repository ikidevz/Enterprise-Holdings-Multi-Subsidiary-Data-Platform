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

PLAN_TYPES = ["prepaid", "postpaid-basic", "postpaid-premium", "broadband"]
BASE_AMOUNTS = {"prepaid": 300, "postpaid-basic": 599,
                "postpaid-premium": 1499, "broadband": 1999}
N_SUBSCRIBERS = 1000
N_RECORDS = 4000

out_dir = ensure_dir("sub_h")

subscriber_schema = [
    {'label': 'subscriber_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("SUBSC")}},
    {'label': 'full_name', 'key_label': 'full_name'},
    {'label': 'email', 'key_label': 'email_address'},
    {'label': 'phone', 'key_label': 'phone', 'options': {'format': "09#########"}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'plan_type', 'key_label': 'custom_list',
     'options': {'values': PLAN_TYPES}},
    {'label': 'activation_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(1500, 30))}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]

subscriber_payload = IkiDataGenerator(
    subscriber_schema).many(N_SUBSCRIBERS).data
subscribers_df = pd.DataFrame(subscriber_payload)
write_csv(subscribers_df, out_dir / "subscribers.csv")

usage_schema = [
    {'label': '_subscribers', 'key_label': 'custom_list',
        'options': {'values': subscribers_df.to_dict("records")}},
    {'label': 'usage_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("USG")}},
    {'label': 'subscriber_id', 'key_label': 'lambda',
     'options': {'func': lambda row: row['_subscribers']['subscriber_id']}},
    {'label': 'plan_type', 'key_label': 'lambda',
     'options': {'func': lambda row: row['_subscribers']['plan_type']}},
    {'label': '_period', 'key_label': 'lambda',
     'options': {'func': lambda: random_date(180, 0)}},
    {'label': 'billing_cycle', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row['_period'])}},
    {'label': 'data_used_gb', 'key_label': 'number',
     'options': {'min': 0.5, 'max': 60, "decimals": 2}},
    {'label': 'voice_minutes', 'key_label': 'number',
     'options': {'min': 0, 'max': 500}},
    {'label': 'sms_count', 'key_label': 'number',
     'options': {'min': 0, 'max': 300}},
    {'label': 'overage_charge', 'key_label': 'lambda',
     'options': {'func': lambda: round(random.choice([0, 0, 0, 150, 300]), 2)}},
    {'label': 'amount_php', 'key_label': 'lambda',
     'options': {'func': lambda row: BASE_AMOUNTS[row['plan_type']] + row['overage_charge']}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'updated_at', 'key_label': 'lambda',
     'options': {'func': lambda row: iso(row['_period'])}},
]

usage_payload = IkiDataGenerator(
    usage_schema).many(N_RECORDS).data
usage_df = pd.DataFrame(usage_payload)
usage_df.drop(columns=['_subscribers', '_period'], inplace=True)
write_csv(usage_df, out_dir / "telco_usage.csv")
print("[OK] SUB_H source files generated.")
