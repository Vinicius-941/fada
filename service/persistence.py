import pandas as pd

from .config import LABELS, MODEL, RISK_WEIGHTS, WRITE_BATCH


def rule_ids(cur):
    cur.executemany("""
        INSERT INTO risk_rules (rule_code, rule_description) VALUES (%s,%s)
        ON DUPLICATE KEY UPDATE rule_id=rule_id
    """, list(LABELS.items()))
    cur.execute("SELECT rule_code, rule_id FROM risk_rules")
    return dict(cur.fetchall())


def nullable(value, precision):
    return None if pd.isna(value) else round(value, precision)


def save(cur, scored, rules):
    total = 0
    for start in range(0, len(scored), WRITE_BATCH):
        rows = list(scored.iloc[start:start+WRITE_BATCH].itertuples(index=False))
        cur.executemany("""
            INSERT INTO risk_analyses
                (transaction_id,model_version,risk_score,risk_level,
                 customer_avg_amount,amount_vs_customer_avg)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, [(r.transaction_id, MODEL, r.risk_score, r.risk_level,
               nullable(r.avg, 2), nullable(r.ratio, 4)) for r in rows])

        # Recupera as chaves reais sem supor que o AUTO_INCREMENT é contíguo.
        marks = ",".join(["%s"] * len(rows))
        cur.execute("SELECT transaction_id, analysis_id FROM risk_analyses "
                    f"WHERE model_version=%s AND transaction_id IN ({marks})",
                    (MODEL, *(r.transaction_id for r in rows)))
        pairs = cur.fetchall()
        ids = dict(pairs)
        if len(ids) != len(rows) or len(pairs) != len(rows):
            raise RuntimeError("Vínculo ambíguo entre análise e transação.")
        alerts = [(rules[k], ids[r.transaction_id], weight, LABELS[k])
                  for r in rows for k, weight in RISK_WEIGHTS.items() if getattr(r, k)]
        for offset in range(0, len(alerts), WRITE_BATCH):
            cur.executemany("""
                INSERT INTO alerts (rule_id,analysis_id,points_added,alert_description)
                VALUES (%s,%s,%s,%s)
            """, alerts[offset:offset+WRITE_BATCH])
        total += len(alerts)
    return total
