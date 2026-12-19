import pandas as pd


def profiles(data):
    if data.isna().any().any() or data.transaction_id.duplicated().any():
        raise ValueError("Histórico com campos ausentes ou IDs duplicados.")
    df = data.sort_values(["client_id", "transaction_at", "transaction_id"],
                          ignore_index=True)
    df["transaction_at"] = pd.to_datetime(df.transaction_at, errors="raise")
    df["amount"] = pd.to_numeric(df.amount, errors="raise")
    if not df.amount.gt(0).all():
        raise ValueError("Valor inválido no histórico.")

    group = df.groupby("client_id", sort=False)
    df["prior_count"] = group.cumcount()
    # O valor corrente nunca compõe sua própria referência.
    prior_sum = group.amount.cumsum().groupby(df.client_id).shift()
    df["avg"] = prior_sum / df.prior_count.where(df.prior_count > 0)
    df["ratio"] = df.amount / df.avg
    df["previous_time"] = group.transaction_at.shift()
    df["city_changed"] = (group.city.shift().ne(df.city)
                          | group.state_code.shift().ne(df.state_code))
    return df


def outside_top_three(df):
    # Contagens anteriores por categoria. Empates na terceira posição são aceitos.
    indicators = pd.get_dummies(df.category_id, dtype="int32")
    counts = indicators.groupby(df.client_id, sort=False).cumsum() - indicators
    own = df.groupby(["client_id", "category_id"], sort=False).cumcount()
    return counts.gt(own, axis=0).sum(axis=1).ge(3)
