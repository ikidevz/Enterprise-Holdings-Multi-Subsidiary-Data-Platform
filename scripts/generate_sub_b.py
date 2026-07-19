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
    PH_CITIES,
    CURRENCY
)


INDUSTRIES = ["retail", "manufacturing", "fmcg", "pharma", "e-commerce"]
SERVICE_TYPES = ["standard", "express", "same-day", "freight"]
N_CLIENTS = 250
N_SHIPMENTS = 1500

out_dir = ensure_dir("sub_b")


clients_schema = [
    {'label': 'client_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("CLIENT")}},
    {'label': 'company_name', 'key_label': 'company_name'},
    {'label': 'industry', 'key_label': 'custom_list',
     'options': {'values': INDUSTRIES}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'contact_email', 'key_label': 'email_address'},
    {'label': 'onboarded_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(1200, 30))}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]

clients_payload = IkiDataGenerator(clients_schema).many(N_CLIENTS).data
clients_df = pd.DataFrame(clients_payload)
write_csv(clients_df, out_dir / "clients.csv")

shipments_schema = [
    {'label': 'shipment_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("SHIP")}},
    {'label': 'client_id', 'key_label': 'custom_list',
     'options': {'values': clients_df["client_id"].tolist()}},
    {'label': 'origin_city', 'key_label': 'custom_list',
     'options': {'values': PH_CITIES}},
    {'label': 'dest_city', 'key_label': 'custom_list',
     'options': {'values': PH_CITIES}},
    {'label': 'service_type', 'key_label': 'custom_list',
     'options': {'values': SERVICE_TYPES}},
    {'label': 'ship_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(90, 0))}},
    {'label': 'expected_del', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(90, 0))}},
    {'label': 'actual_del', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(90, 0))}},
    {'label': 'delay_days', 'key_label': 'number',
     'options': {'min': 0, 'max': 30}},
    {'label': 'weight_kg', 'key_label': 'number',
     'options': {'min': 1, 'max': 1000, "decimals": 2}},
    {'label': 'volume_cbm', 'key_label': 'number',
     'options': {'min': 0.1, 'max': 100, "decimals": 2}},
    {'label': 'freight_revenue', 'key_label': 'number',
     'options': {'min': 100, 'max': 10000, "decimals": 2}},
    {'label': 'fuel_surcharge', 'key_label': 'number',
     'options': {'min': 10, 'max': 500, "decimals": 2}},
    {'label': 'total_revenue', 'key_label': 'number',
     'options': {'min': 110, 'max': 10500, "decimals": 2}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'modified_ts', 'key_label': 'lambda',
     'options': {'func': lambda: iso(random_date(30, 0))}},
]

shipments_payload = IkiDataGenerator(shipments_schema).many(N_SHIPMENTS).data
shipments_df = pd.DataFrame(shipments_payload)
write_csv(shipments_df, out_dir / "shipments.csv")
print("[OK] SUB_B source files generated.")
