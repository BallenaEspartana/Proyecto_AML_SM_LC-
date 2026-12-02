"""Subsampling con contexto para LI-Medium_Trans.csv y LI-Medium_accounts.csv.

Usa únicamente la librería estándar de Python (csv, random, pathlib) en 2 pasadas
para procesar el archivo de ~3 GB con uso mínimo de RAM:
1. Identifica todas las cuentas involucradas en Is Laundering == 1 y una muestra
   de cuentas legítimas.
2. Extrae el historial completo de esas cuentas en ambos CSVs.
"""

import csv
from pathlib import Path
import random

DATA_DIR = Path("/home/luis/Descargas/ML")
TRANS_PATH = DATA_DIR / "LI-Medium_Trans.csv"
ACCOUNTS_PATH = DATA_DIR / "LI-Medium_accounts.csv"

OUT_TRANS = DATA_DIR / "LI-Medium_Trans_sub.csv"
OUT_ACCOUNTS = DATA_DIR / "LI-Medium_accounts_sub.csv"

RANDOM_SEED = 42
N_LEGIT_ACCOUNTS = 3_500


def main() -> None:
    rng = random.Random(RANDOM_SEED)

    laundering_accounts: set[str] = set()
    legit_pool: set[str] = set()
    total_rows = 0
    total_laundering = 0

    print("Pasada 1: escaneando cuentas ilícitas y pool de cuentas legítimas...")
    with TRANS_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        # Indices: 2=Account (origen), 4=Account (destino), 10=Is Laundering
        for idx, row in enumerate(reader):
            total_rows += 1
            src_acc = row[2]
            dst_acc = row[4]
            is_laund = row[10] == "1"

            if is_laund:
                total_laundering += 1
                laundering_accounts.add(src_acc)
                laundering_accounts.add(dst_acc)
            elif len(legit_pool) < 50_000 and idx % 200 == 0:
                legit_pool.add(src_acc)

    legit_pool -= laundering_accounts
    selected_legit = set(
        rng.sample(sorted(legit_pool), min(N_LEGIT_ACCOUNTS, len(legit_pool)))
    )
    target_accounts = laundering_accounts | selected_legit

    print(
        f"Total filas originales: {total_rows:,} | "
        f"Lavado (Is Laundering==1): {total_laundering:,} | "
        f"Cuentas en lavado: {len(laundering_accounts):,} | "
        f"Cuentas legítimas agregadas: {len(selected_legit):,}"
    )

    print("Pasada 2: extrayendo historial completo de las cuentas seleccionadas...")
    kept_rows = 0
    kept_laundering = 0
    sub_accs: set[str] = set()

    # Renombrar el segundo 'Account' a 'Account.1' para evitar ambigüedad en Pandas/Colab
    out_header = list(header)
    if out_header[4] == "Account":
        out_header[4] = "Account.1"

    with (
        TRANS_PATH.open("r", encoding="utf-8", newline="") as fin,
        OUT_TRANS.open("w", encoding="utf-8", newline="") as fout,
    ):
        reader = csv.reader(fin)
        writer = csv.writer(fout)
        next(reader)
        writer.writerow(out_header)

        for row in reader:
            src_acc = row[2]
            dst_acc = row[4]
            if src_acc in target_accounts or dst_acc in target_accounts:
                writer.writerow(row)
                kept_rows += 1
                if row[10] == "1":
                    kept_laundering += 1
                sub_accs.add(src_acc)
                sub_accs.add(dst_acc)

    pct = (kept_laundering / kept_rows * 100) if kept_rows else 0.0
    print(
        f"Guardado {OUT_TRANS.name}: {kept_rows:,} filas "
        f"({kept_laundering:,} lavado, {pct:.2f}%)"
    )

    print("Filtrando LI-Medium_accounts.csv para las cuentas del subconjunto...")
    kept_accs = 0
    with (
        ACCOUNTS_PATH.open("r", encoding="utf-8", newline="") as fin,
        OUT_ACCOUNTS.open("w", encoding="utf-8", newline="") as fout,
    ):
        reader = csv.reader(fin)
        writer = csv.writer(fout)
        acc_header = next(reader)
        writer.writerow(acc_header)
        # Index 2 = Account Number
        for row in reader:
            if row[2] in sub_accs:
                writer.writerow(row)
                kept_accs += 1

    print(f"Guardado {OUT_ACCOUNTS.name}: {kept_accs:,} cuentas")


if __name__ == "__main__":
    main()
