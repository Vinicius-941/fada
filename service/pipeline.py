from collections import Counter

from .config import CLIENT_BATCH, MODEL
from .data_loader import history, monthly_limits, pending
from .database import session
from .persistence import rule_ids, save
from .scoring import score


def run_pipeline(dry_run=False):
    counts = Counter()
    with session() as (db, cur):
        work = pending(cur)
        print(f"Modelo {MODEL} | Aprovadas pendentes: {len(work):,}", flush=True)
        if work.empty:
            return counts
        limits = monthly_limits(cur, work.month.unique())
        rules = {} if dry_run else rule_ids(cur)
        work.sort_values("client_id", inplace=True, ignore_index=True)
        # Um cliente e todas as suas contas permanecem no mesmo lote.
        chunks = (work.client_id.ne(work.client_id.shift()).cumsum() - 1) // CLIENT_BATCH
        for number, batch in work.groupby(chunks):
            data = history(cur, batch.client_id.unique())
            result = score(data, limits, batch.transaction_id)
            if len(result) != len(batch):
                raise RuntimeError("O histórico mudou durante a leitura. Execute novamente.")
            if not dry_run:
                counts["alerts"] += save(cur, result, rules)
                db.commit()
            counts.update(result.risk_level.tolist())
            counts["analyzed"] += len(result)
            print(f"Lote {number+1}: {counts['analyzed']:,}/{len(work):,}", flush=True)
    return counts
