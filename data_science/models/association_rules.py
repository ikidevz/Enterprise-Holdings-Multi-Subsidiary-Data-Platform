import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules


def mine_sector_bundles(basket_df: pd.DataFrame, min_support: float = 0.02):
    matrix = (
        basket_df.pivot_table(
            index="group_customer_key", columns="subsidiary_code",
            values="has_engagement", fill_value=0,
        ).astype(bool)
    )
    frequent = apriori(matrix, min_support=min_support, use_colnames=True)
    rules = association_rules(frequent, metric="lift", min_threshold=1.0)
    return frequent, rules.sort_values("lift", ascending=False)
