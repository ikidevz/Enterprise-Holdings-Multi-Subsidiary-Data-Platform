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

OCCUPATIONS = ["employed", "self-employed",
               "business-owner", "professional", "retired"]
PRODUCT_LINES = ["life", "health", "motor", "property", "bancassurance-life"]
STATUSES = ["active", "active", "active", "lapsed", "cancelled"]
N_POLICYHOLDERS = 600
N_POLICIES = 1000

out_dir = ensure_dir("sub_j")

policy_holders_schema = [
    {'label': 'policyholder_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("PH")}},
    {'label': 'full_name', 'key_label': 'full_name'},
    {'label': 'email', 'key_label': 'email_address'},
    {'label': 'phone', 'key_label': 'phone', 'options': {'format': "09#########"}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'occupation', 'key_label': 'custom_list',
     'options': {'values': OCCUPATIONS}},
    {'label': 'join_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(1500, 30))}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]
policy_holders_payload = IkiDataGenerator(
    policy_holders_schema).many(N_POLICYHOLDERS).data
policy_holders_df = pd.DataFrame(policy_holders_payload)
write_csv(policy_holders_df, out_dir / "policyholders.csv")


policies_schema = [
    {'label': '_policyholders', 'key_label': 'custom_list',
        'options': {'values': policy_holders_df.to_dict("records")}},
    {'label': 'policy_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("POL")}},
    {'label': 'policyholder_id', 'key_label': 'lambda',
     'options': {'func': lambda row: row['_policyholders']['policyholder_id']}},
    {'label': 'product_line', 'key_label': 'custom_list',
     'options': {'values': PRODUCT_LINES}},
    {'label': 'sum_insured_php', 'key_label': 'number',
     'options': {'min': 100000, 'max': 10000000, "decimals": 2}},
    {'label': 'premium_php', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row["sum_insured_php"] * random.uniform(0.01, 0.05), 2)}},
    {'label': 'policy_status', 'key_label': 'custom_list',
     'options': {'values': STATUSES}},
    {'label': '_issue', 'key_label': 'lambda',
     'options': {'func': lambda: random_date(700, 30)}},
    {'label': 'issue_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row['_issue'])}},
    {'label': 'expiry_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row['_issue'] + timedelta(days=random.randint(365, 1825)))}},
    {'label': 'claims_ytd_php', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row["premium_php"] * random.uniform(0, 1.2), 2) if random.random() < 0.3 else 0}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'updated_at', 'key_label': 'lambda',
     'options': {'func': lambda: iso(random_date(30, 0))}},
]


policies_payload = IkiDataGenerator(policies_schema).many(N_POLICIES).data
policies_df = pd.DataFrame(policies_payload)
policies_df.drop(columns=['_policyholders', '_issue'], inplace=True)
write_csv(policies_df, out_dir / "insurance_policies.csv")
print("[OK] SUB_J source files generated.")
