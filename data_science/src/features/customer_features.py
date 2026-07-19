import pandas as pd
from ..data_access import read_marts


def get_customer_rfm() -> "pd.DataFrame":
    return read_marts("select * from marts.feat_customer_rfm")


def get_customer_sector_basket() -> "pd.DataFrame":
    return read_marts("select * from marts.feat_customer_sector_basket")
