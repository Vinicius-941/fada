"""Resumo descritivo limitado às investigações encerradas do modelo selecionado."""

from .config import MODEL
from .database import session


def review():
    with session() as (_, cur):
        cur.execute("""
            SELECT r.risk_score >= 40 AS flagged, i.fraud_confirmed, COUNT(*)
            FROM risk_analyses r
            JOIN investigations i ON i.transaction_id=r.transaction_id
            WHERE r.model_version=%s AND i.investigation_status='CLOSED'
              AND i.fraud_confirmed IN (0,1)
            GROUP BY flagged, i.fraud_confirmed
        """, (MODEL,))
        counts = {(flag, outcome): n for flag, outcome, n in cur.fetchall()}

    print(f"Modelo {MODEL} | Casos encerrados com decisão: {sum(counts.values()):,}")
    if not counts:
        return
    print("Amostra selecionada e simulada. Não extrapole para a população.")
    print("Risco             Confirmadas   Descartadas")
    for flag, label in [(1, "Alto ou crítico"), (0, "Baixo ou médio")]:
        print(f"{label:16} {counts.get((flag, 1), 0):12,} {counts.get((flag, 0), 0):13,}")
