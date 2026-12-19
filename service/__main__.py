import argparse
from time import perf_counter

from mysql.connector import Error

from .pipeline import run_pipeline
from .review import review


def main():
    parser = argparse.ArgumentParser(description="Análise de risco do FADA")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--review", action="store_true", help="Consultar investigações encerradas")
    mode.add_argument("--dry-run", action="store_true", help="Calcular sem gravar")
    args = parser.parse_args()
    start = perf_counter()
    try:
        if args.review:
            return review()
        counts = run_pipeline(args.dry_run)
    except (Error, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Falha na análise: {exc}\n")
    print("Simulação sem gravação" if args.dry_run else "Gravação concluída")
    for label in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
        print(f"{label}: {counts[label]:,}")
    if not args.dry_run:
        print(f"Alertas gravados: {counts['alerts']:,}")
    print(f"Tempo: {perf_counter()-start:.1f} s")


if __name__ == "__main__":
    main()
