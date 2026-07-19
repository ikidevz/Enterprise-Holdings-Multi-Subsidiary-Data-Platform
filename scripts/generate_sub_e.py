import random
import pandas as pd
from datetime import timedelta
from ikidatagen import IkiDataGenerator

from generator_utils import (
    PH_CITIES,
    ensure_dir,
    random_date,
    iso_date,
    random_id,
    write_csv,
    PH_REGIONS,
)

TENANT_COLUMNS = ["tenant_id", "tenant_name", "business_type", "contact_email",
                  "contact_phone", "region", "is_active"]
LEASE_COLUMNS = ["contract_id", "property_id", "tenant_id", "unit_type", "lease_type",
                 "area_sqm", "start_date", "end_date", "term_years", "monthly_rent_php",
                 "annual_rent_php", "security_deposit", "rent_escalation_pct",
                 "status", "city"]

BUSINESS_TYPES = ["retail-chain", "f&b",
                  "professional-services", "individual", "co-working"]
UNIT_TYPES = ["retail-space", "office", "residential-condo", "warehouse"]
LEASE_TYPES = ["fixed", "renewable"]
STATUSES = ["ACTIVE", "ACTIVE", "ACTIVE", "EXPIRED", "TERMINATED"]
N_TENANTS = 500
N_LEASES = 600

out_dir = ensure_dir("sub_e")

tenants_schema = [
    {'label': 'tenant_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("TENANT")}},
    {'label': 'tenant_name', 'key_label': 'company_name'},
    {'label': 'business_type', 'key_label': 'custom_list',
     'options': {'values': BUSINESS_TYPES}},
    {'label': 'contact_email', 'key_label': 'email_address'},
    {'label': 'contact_phone', 'key_label': 'phone',
        'options': {'format': "09#########"}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]

tenants_payload = IkiDataGenerator(tenants_schema).many(N_TENANTS).data
tenants_df = pd.DataFrame(tenants_payload)
write_csv(tenants_df, out_dir / "tenants.csv")

leases_schema = [
    {'label': 'contract_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("LEASE")}},
    {'label': 'property_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("PROP")}},
    {'label': 'tenant_id', 'key_label': 'custom_list',
     'options': {'values': tenants_df["tenant_id"].tolist()}},
    {'label': 'unit_type', 'key_label': 'custom_list',
     'options': {'values': UNIT_TYPES}},
    {'label': 'lease_type', 'key_label': 'custom_list',
     'options': {'values': LEASE_TYPES}},
    {'label': 'area_sqm', 'key_label': 'number',
     'options': {'min': 20, 'max': 500, "decimals": 2}},
    {'label': '_start_date', 'key_label': 'lambda',
     'options': {'func': lambda: random_date(1800, 30)}},
    {'label': '_term_years', 'key_label': 'custom_list',
     'options': {'values': [1, 2, 3, 4, 5]}},
    {'label': 'start_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_start_date"])}},
    {'label': 'end_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_start_date"] + timedelta(days=row["_term_years"] * 365))}},
    {'label': 'term_years', 'key_label': 'lambda',
     'options': {'func': lambda row: row["_term_years"]}},
    {'label': 'monthly_rent_php', 'key_label': 'number',
     'options': {'min': 10000, 'max': 500000, "decimals": 2}},
    {'label': 'annual_rent_php', 'key_label': 'lambda',
     'options': {'func': lambda row: str(round(row["monthly_rent_php"] * 12, 2))}},
    {'label': 'security_deposit', 'key_label': 'lambda',
     'options': {'func': lambda row: str(round(row["monthly_rent_php"] * random.choice([1, 2, 3]), 2))}},
    {'label': 'rent_escalation_pct', 'key_label': 'number',
     'options': {'min': 3, 'max': 8, "decimals": 2}},
    {'label': 'status', 'key_label': 'custom_list',
     'options': {'values': STATUSES}},
    {'label': 'city', 'key_label': 'custom_list',
     'options': {'values': PH_CITIES}},
]

leases_payload = IkiDataGenerator(leases_schema).many(N_LEASES).data
leases_df = pd.DataFrame(leases_payload)
leases_df = leases_df.drop(columns=["_start_date", "_term_years"])
write_csv(leases_df, out_dir / "lease_contracts.csv")
print("[OK] SUB_E source files generated.")
