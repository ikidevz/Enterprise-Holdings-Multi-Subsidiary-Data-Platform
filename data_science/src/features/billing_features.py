import pandas as pd
from ..data_access import read_marts


def get_recurring_billing(subsidiary_code: str) -> "pd.DataFrame":
    """subsidiary_code: one of 'SUB_F', 'SUB_G', 'SUB_H' (Energy/Water/Telco)."""
    return read_marts(f"""
        select * from marts.fct_recurring_billing
        where subsidiary_code = '{subsidiary_code}'
    """)
