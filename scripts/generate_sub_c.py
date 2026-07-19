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


EMPLOYMENT_TYPES = ["employed", "self-employed", "business-owner", "ofw"]
LOAN_TYPES = ["personal", "auto", "housing", "sme-working-capital"]
STATUSES = ["current", "current", "current", "past-due", "written-off"]
N_BORROWERS = 400
N_LOANS = 1200

out_dir = ensure_dir("sub_c")

borrowers_schema = [
    {'label': 'borrower_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("BORR")}},
    {'label': 'full_name', 'key_label': 'full_name'},
    {'label': 'email', 'key_label': 'email_address'},
    {'label': 'phone', 'key_label': 'phone', 'options': {'format': "09#########"}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'employment_type', 'key_label': 'custom_list',
     'options': {'values': EMPLOYMENT_TYPES}},
    {'label': 'credit_score', 'key_label': 'number',
     'options': {'min': 500, 'max': 850}},
    {'label': 'join_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(1500, 30))}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]

borrowers_payload = IkiDataGenerator(borrowers_schema).many(N_BORROWERS).data
borrowers_df = pd.DataFrame(borrowers_payload)
write_csv(borrowers_df, out_dir / "borrowers.csv")

loans_schema = [
    {'label': 'loan_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("LOAN")}},
    {'label': 'borrower_id', 'key_label': 'custom_list',
     'options': {'values': borrowers_df["borrower_id"].tolist()}},
    {'label': 'loan_type', 'key_label': 'custom_list',
     'options': {'values': LOAN_TYPES}},
    {'label': '_origination', 'key_label': 'lambda',
     'options': {'func': lambda: random_date(900, 30)}},
    {'label': '_term', 'key_label': 'custom_list',
     'options': {'values': [12, 24, 36, 48, 60]}},
    {'label': 'origination_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_origination"])}},
    {'label': 'maturity_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_origination"] + timedelta(days=row["_term"] * 30))}},
    {'label': 'term_months', 'key_label': 'lambda',
     'options': {'func': lambda row: row["_term"]}},
    {'label': 'principal_amount', 'key_label': 'number',
     'options': {'min': 1000, 'max': 3000000, "decimals": 2}},
    {'label': 'interest_rate', 'key_label': 'number',
     'options': {'min': 6.5, 'max': 24.0, "decimals": 2}},
    {'label': 'outstanding_balance', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row["principal_amount"] * random.uniform(0.1, 0.95), 2)}},
    {'label': 'monthly_payment', 'key_label': 'lambda',
     'options': {'func': lambda row: round(row["principal_amount"] / row["_term"], 2)}},
    {'label': 'loan_status', 'key_label': 'custom_list',
     'options': {'values': STATUSES}},
    {'label': 'days_past_due', 'key_label': 'lambda',
     'options': {'func': lambda row: random.choice([0, 0, 0, 15, 45, 90]) if row['loan_status'] != "current" else 0}},
    {'label': 'branch_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("BR", 3)}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'last_updated', 'key_label': 'lambda',
     'options': {'func': lambda: iso(random_date(30, 0))}},
]

loans_payload = IkiDataGenerator(loans_schema).many(N_LOANS).data
loans_df = pd.DataFrame(loans_payload)
loans_df.drop(columns=["_origination", "_term"], inplace=True)
write_csv(loans_df, out_dir / "loan_accounts.csv")
print("[OK] SUB_C source files generated.")
