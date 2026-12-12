"""Tabela de splits (desdobramentos/grupamentos) de cada ação, via Yahoo (yfinance Ticker.splits).

Os parquet de dados/acao trazem o preço AJUSTADO por split. O screener precisa do preço DA ÉPOCA para o item 2
(preço >= US$ 10) e para o número redondo do item 37 (bug B1 da revisão de 12/12/2026). O preço da época no dia t é
    preço ajustado(t) × produto dos fatores dos splits com data > t.

    python scripts/baixar_splits.py --lista universo/sp500.csv --lista universo/etfs_setor.csv
Saída: dados/_splits.parquet (simbolo, data, fator). fator = ações novas por ação antiga (4.0 = 4:1; 0.1 = 1:10).
Ativo sem split no Yahoo não aparece na tabela (fator acumulado = 1).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main() -> None:
    import yfinance as yf
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", action="append", default=None)
    ap.add_argument("--dados", default="dados")
    a = ap.parse_args()
    listas = a.lista or ["universo/sp500.csv", "universo/etfs_setor.csv"]
    simbolos: list[str] = []
    for arq in listas:
        simbolos += pd.read_csv(arq, comment="#")["simbolo"].astype(str).tolist()
    simbolos = list(dict.fromkeys(simbolos))
    linhas, falhas, sem = [], [], 0
    for i, s in enumerate(simbolos):
        try:
            sp = yf.Ticker(s.replace(".", "-")).splits
            if sp is None or len(sp) == 0:
                sem += 1
            else:
                for d, f in sp.items():
                    if f and f > 0:
                        linhas.append({"simbolo": s, "data": pd.Timestamp(d).tz_localize(None).normalize(),
                                       "fator": float(f)})
        except Exception as e:  # noqa: BLE001
            falhas.append(f"{s}: {e}")
        if i % 50 == 0:
            print(f"  {i}/{len(simbolos)} ({len(falhas)} falhas)", flush=True)
            time.sleep(1)
    df = pd.DataFrame(linhas, columns=["simbolo", "data", "fator"]).drop_duplicates()
    if len(falhas) > 0.2 * len(simbolos):
        raise SystemExit(f"falhas demais ({len(falhas)} de {len(simbolos)}): não gravo tabela incompleta\n"
                         + "\n".join(falhas[:20]))
    df.to_parquet(Path(a.dados) / "_splits.parquet")
    print(f"{len(df)} splits, {df['simbolo'].nunique()} ativos com split, {sem} sem split, {len(falhas)} falhas")
    for f in falhas:
        print("  !!", f)


if __name__ == "__main__":
    main()
