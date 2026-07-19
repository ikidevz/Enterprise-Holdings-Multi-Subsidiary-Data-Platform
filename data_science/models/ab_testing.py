import numpy as np
import pandas as pd
from scipy import stats


def cohens_d(x: pd.Series, y: pd.Series) -> float:
    x = x.dropna()
    y = y.dropna()

    nx = len(x)
    ny = len(y)

    pooled_std = np.sqrt(
        (
            (nx - 1) * x.var(ddof=1)
            + (ny - 1) * y.var(ddof=1)
        )
        / (nx + ny - 2)
    )

    if pooled_std == 0:
        return np.nan

    return (x.mean() - y.mean()) / pooled_std


def evaluate_ab_test(
    metric_df: pd.DataFrame,
    group_col: str,
    metric_col: str,
):
    treatment = (
        metric_df.loc[
            metric_df[group_col] == "treatment",
            metric_col,
        ]
        .dropna()
    )

    control = (
        metric_df.loc[
            metric_df[group_col] == "control",
            metric_col,
        ]
        .dropna()
    )

    if len(treatment) < 2 or len(control) < 2:
        raise ValueError(
            "Both treatment and control need at least 2 observations."
        )

    t_stat, p_value = stats.ttest_ind(
        treatment,
        control,
        equal_var=False,
    )

    treatment_mean = treatment.mean()
    control_mean = control.mean()

    lift_pct = (
        np.nan
        if control_mean == 0
        else (treatment_mean - control_mean) / control_mean * 100
    )

    return {
        "treatment_n": len(treatment),
        "control_n": len(control),
        "treatment_mean": treatment_mean,
        "control_mean": control_mean,
        "lift_pct": lift_pct,
        "t_stat": t_stat,
        "p_value": p_value,
        "cohens_d": cohens_d(treatment, control),
        "significant_at_5pct": p_value < 0.05,
    }
