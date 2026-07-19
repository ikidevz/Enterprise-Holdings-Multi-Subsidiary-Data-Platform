import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


def build_subsidiary_similarity(basket_df: pd.DataFrame) -> pd.DataFrame:
    """
    Item-based CF: subsidiaries are 'items', customers are 'users'.
    Two subsidiaries are similar if the same customers tend to engage with both
    (e.g. SUB_C bank customers who are also SUB_J policyholders).
    """
    matrix = basket_df.pivot_table(
        index="group_customer_key", columns="subsidiary_code",
        values="has_engagement", fill_value=0,
    )
    sim = cosine_similarity(matrix.T)
    return pd.DataFrame(sim, index=matrix.columns, columns=matrix.columns)


def recommend_next_subsidiary(customer_key, basket_df: pd.DataFrame, similarity_df: pd.DataFrame, top_n: int = 2):
    engaged = basket_df.loc[basket_df["group_customer_key"]
                            == customer_key, "subsidiary_code"].tolist()
    if not engaged:
        return []
    scores = similarity_df[engaged].mean(
        axis=1).drop(labels=engaged, errors="ignore")
    return scores.sort_values(ascending=False).head(top_n).index.tolist()
