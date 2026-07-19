import pandas as pd
from ..data_access import read_marts


def get_shipments() -> "pd.DataFrame":
    return read_marts("select * from marts.fct_shipments")


def get_loans() -> "pd.DataFrame":
    return read_marts("select * from marts.fct_loans")


def get_hotel_bookings(subsidiary_code: str = "SUB_I") -> "pd.DataFrame":
    return read_marts(f"select * from marts.fct_hotel_bookings where subsidiary_code = '{subsidiary_code}'")


def get_insurance_policies() -> "pd.DataFrame":
    return read_marts("select * from marts.fct_insurance_policies")
