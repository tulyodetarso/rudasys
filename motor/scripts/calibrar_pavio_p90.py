"""Percentil 90 do pavio médio de 20 candles (item 7 do screener) no universo, SÓ com dados 2007–2024.

Pré-registro (docs/diagnostico/pre_registro_calibracao_2026-12-12.md, seção 2): o item 7 veta só se o pavio médio
dos 20 candles estiver acima do percentil 90 do universo (todas as ações-dia 2007–2024). Este script calcula esse
número uma vez; o resultado fica gravado como constante em rudasys/screener_ruda.py (PAVIO_P90_UNIVERSO).
Não usa resultado de trade (R) nem dados de 2025 em diante (o cofre).

    python scripts/calibrar_pavio_p90.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from rudasys.screener_ruda import pavio_medio_20  # noqa: E402

INI, FIM = pd.Timestamp("2007-01-01"), pd.Timestamp("2025-01-01")


def main() -> None:
    u = pd.read_csv(RAIZ / "universo" / "sp500.csv")
    vals, n_ativos = [], 0
    for s in u["simbolo"]:
        arq = RAIZ / "dados" / "acao" / f"{s}.parquet"
        if not arq.exists():
            continue
        df = pd.read_parquet(arq)
        df = df[df.index < FIM]                                     # nada do cofre entra no cálculo
        p = pavio_medio_20(df)
        p = p[(p.index >= INI) & (p.index < FIM)].dropna()
        if len(p):
            vals.append(p.to_numpy())
            n_ativos += 1
    v = np.concatenate(vals)
    q = {k: float(np.percentile(v, k)) for k in (10, 50, 90)}
    print(f"{n_ativos} ações, {len(v)} ações-dia de {INI.date()} a 2024-12-31")
    print("P10 = %.4f  P50 = %.4f  P90 = %.4f" % (q[10], q[50], q[90]))


if __name__ == "__main__":
    main()
