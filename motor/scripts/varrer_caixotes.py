"""Procura rompimentos de caixote nos dados guardados em dados/.

    python scripts/varrer_caixotes.py --lista universo/exemplos_ouro.csv --desde 2023-01-01

Gera dados/_sinais_caixote.csv (um sinal por linha, com o checklist dos 7 itens).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.data.store import Armazem  # noqa: E402
from rudasys.setups.caixote import varrer  # noqa: E402
from rudasys.universe import carregar  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", required=True)
    ap.add_argument("--desde", default=None)
    ap.add_argument("--dados", default="dados")
    a = ap.parse_args()
    arm = Armazem(a.dados)
    desde = pd.Timestamp(a.desde) if a.desde else None
    todos = []
    for ativo in carregar(a.lista):
        df = arm.ler(ativo)
        if len(df) < 60:
            continue
        s = varrer(df, usa_volume=ativo.classe.usa_volume, desde=desde)
        if not s.empty:
            s.insert(0, "simbolo", ativo.simbolo)
            todos.append(s)
            print(f"  {ativo.simbolo:8s} {len(s):3d} rompimentos  "
                  f"(A: {(s['classe_trade'] == 'A').sum()}, B: {(s['classe_trade'] == 'B').sum()})")
    if todos:
        out = pd.concat(todos).sort_values("date")
        out.to_csv(Path(a.dados) / "_sinais_caixote.csv", index=False)
        print(f"\n{len(out)} sinais salvos em {Path(a.dados) / '_sinais_caixote.csv'}")
    else:
        print("nenhum sinal")


if __name__ == "__main__":
    main()
