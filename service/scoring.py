import pandas as pd

from . import config as cfg
from .profiling import outside_top_three, profiles


def score(history, limits, pending_ids):
    df = profiles(history)
    time = df.transaction_at
    month = time.dt.year * 100 + time.dt.month
    enough = df.prior_count >= cfg.MIN_CUSTOMER_HISTORY
    first = time.groupby(df.client_id).shift(cfg.BURST_TRANSACTION_COUNT - 1)
    df["high_amount"] = df.amount.gt(month.map(limits).fillna(float("inf")))
    df["unusual_customer_amount"] = enough & df.ratio.ge(cfg.CUSTOMER_AMOUNT_MULTIPLIER)
    df["unusual_hour"] = time.dt.hour.between(cfg.UNUSUAL_HOUR_START, cfg.UNUSUAL_HOUR_END)
    df["transaction_burst"] = (time - first).le(pd.Timedelta(minutes=cfg.BURST_WINDOW_MINUTES))
    df["rapid_city_change"] = df.city_changed & (
        time - df.previous_time
    ).le(pd.Timedelta(minutes=cfg.RAPID_CITY_CHANGE_MINUTES))
    df["unusual_category"] = enough & outside_top_three(df)
    result = df.loc[df.transaction_id.isin(pending_ids)].copy()
    result["risk_score"] = sum(result[k] * w for k, w in cfg.RISK_WEIGHTS.items()).clip(upper=100)
    result["risk_level"] = pd.cut(result.risk_score, [-1, 19, 39, 69, 100],
                                  labels=["LOW", "MEDIUM", "HIGH", "CRITICAL"])
    return result
