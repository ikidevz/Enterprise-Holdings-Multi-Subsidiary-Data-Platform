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

LOYALTY_TIERS = ["silver", "gold", "platinum", "none"]
PROPERTIES = ["HOLDINGS-BORACAY", "HOLDINGS-BGC",
              "HOLDINGS-CEBU", "HOLDINGS-BAGUIO", "HOLDINGS-DAVAO"]
ROOM_TYPES = ["standard", "deluxe", "suite", "villa"]
CHANNELS = ["direct", "ota-agoda", "ota-booking", "travel-agent"]
STATUSES = ["confirmed", "confirmed", "checked-out", "cancelled", "no-show"]
N_GUESTS = 900
N_BOOKINGS = 2200

out_dir = ensure_dir("sub_i")

guests_schema = [
    {'label': 'guest_id', 'key_label': 'lambda',
        'options': {'func': lambda: random_id("GUEST")}},
    {'label': 'full_name', 'key_label': 'full_name'},
    {'label': 'email', 'key_label': 'email_address'},
    {'label': 'phone', 'key_label': 'phone', 'options': {'format': "09#########"}},
    {'label': 'region', 'key_label': 'custom_list',
     'options': {'values': PH_REGIONS}},
    {'label': 'loyalty_tier', 'key_label': 'custom_list',
     'options': {'values': LOYALTY_TIERS}},
    {'label': 'join_date', 'key_label': 'lambda',
     'options': {'func': lambda: iso_date(random_date(1500, 30))}},
    {'label': 'is_active', 'key_label': 'lambda',
     'options': {'func': lambda: random.random() > 0.25}},
]
guests_payload = IkiDataGenerator(guests_schema).many(N_GUESTS).data
guests_df = pd.DataFrame(guests_payload)
write_csv(guests_df, out_dir / "guests.csv")


bookings_schema = [
    {'label': '_guests', 'key_label': 'custom_list',
        'options': {'values': guests_df.to_dict("records")}},
    {'label': 'booking_id', 'key_label': 'lambda',
     'options': {'func': lambda: random_id("BOOK")}},
    {'label': 'guest_id', 'key_label': 'lambda',
     'options': {'func': lambda row: row['_guests']['guest_id']}},
    {'label': 'property_code', 'key_label': 'custom_list',
     'options': {'values': PROPERTIES}},
    {'label': 'room_type', 'key_label': 'custom_list',
     'options': {'values': ROOM_TYPES}},
    {'label': '_checkin_date', 'key_label': 'lambda',
     'options': {'func': lambda: random_date(200, -60)}},
    {'label': 'checkin_date', 'key_label': 'lambda',
     'options': {'func': lambda row: iso_date(row["_checkin_date"])}},
    {'label': 'checkout_date', 'key_label': 'lambda',
        'options': {'func': lambda row: iso_date(row["_checkin_date"] + timedelta(days=random.randint(1, 10)))}},
    {'label': 'nights', 'key_label': 'number',
     'options': {'min': 1, 'max': 10}},
    {'label': 'rate_php', 'key_label': 'number',
     'options': {'min': 2500, 'max': 25000, "decimals": 2}},
    {'label': 'occupancy_status', 'key_label': 'custom_list',
     'options': {'values': STATUSES}},
    {'label': 'channel', 'key_label': 'custom_list',
     'options': {'values': CHANNELS}},
    {'label': 'currency', 'key_label': 'lambda',
     'options': {'func': lambda: CURRENCY}},
    {'label': 'updated_at', 'key_label': 'lambda',
     'options': {'func': lambda row: iso(row['_checkin_date'])}},
]

bookings_payload = IkiDataGenerator(bookings_schema).many(N_BOOKINGS).data
bookings_df = pd.DataFrame(bookings_payload)
bookings_df.drop(columns=['_guests', '_checkin_date'], inplace=True)
write_csv(bookings_df, out_dir / "hotel_bookings.csv")
print("[OK] SUB_I source files generated.")
