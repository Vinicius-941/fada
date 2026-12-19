import pandas as pd

from .config import MODEL


def pending(cur):
    """Seleciona apenas as chaves necessárias para organizar as pendências."""
    cur.execute("""
        SELECT t.transaction_id, a.client_id, EXTRACT(YEAR_MONTH FROM t.transaction_at)
        FROM transactions t JOIN accounts a ON a.account_id=t.account_id
        WHERE t.transaction_status='APPROVED'
          AND NOT EXISTS (
            SELECT 1 FROM risk_analyses r
            WHERE r.transaction_id=t.transaction_id AND r.model_version=%s
          )
    """, (MODEL,))
    return pd.DataFrame(cur.fetchall(), columns=["transaction_id", "client_id", "month"])


def monthly_limits(cur, months):
    """Calcula o limite global de cada mês usando apenas o mês anterior."""
    limits = {}
    for key in sorted(set(months)):
        end = pd.Timestamp(year=int(key)//100, month=int(key)%100, day=1)
        start = end - pd.DateOffset(months=1)
        cur.execute("""
            SELECT amount FROM transactions
            WHERE transaction_status='APPROVED'
              AND transaction_at >= %s AND transaction_at < %s
        """, (start.to_pydatetime(), end.to_pydatetime()))
        values = pd.Series([row[0] for row in cur.fetchall()], dtype=float)
        if len(values) >= 5:
            q1, q3 = values.quantile([0.25, 0.75])
            limits[key] = q3 + 1.5 * (q3 - q1)
    return limits


def history(cur, clients):
    marks = ",".join(["%s"] * len(clients))
    cur.execute(f"""
        SELECT t.transaction_id, a.client_id, t.transaction_at, t.amount,
               t.category_id, t.city, t.state_code, t.payment_method_id
        FROM accounts a JOIN transactions t ON t.account_id=a.account_id
        WHERE a.client_id IN ({marks}) AND t.transaction_status='APPROVED'
    """, tuple(map(int, clients)))
    return pd.DataFrame(cur.fetchall(), columns=cur.column_names)
