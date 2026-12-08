"""Datas de resultado trimestral (earnings) de cada ação, via Yahoo. O Rudá não opera notícia,
mas checa se tem earnings perto (aulas: "alertar earnings"; "perto de earnings, apertar stop ou aceitar o gap").

    python scripts/baixar_earnings.py --lista universo/sp500.csv
Saída: dados/_earnings.parquet (simbolo, data)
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
    ap.add_argument("--lista", default="universo/sp500.csv")
    ap.add_argument("--dados", default="dados")
    a = ap.parse_args()
    simbolos = pd.read_csv(a.lista, comment="#")["simbolo"].astype(str).tolist()
    linhas, falhas = [], 0
    for i, s in enumerate(simbolos):
        try:
            ed = yf.Ticker(s.replace(".", "-")).get_earnings_dates(limit=100)
            if ed is not None and len(ed):
                for d in ed.index:
                    linhas.append({"simbolo": s, "data": pd.Timestamp(d).tz_localize(None).normalize()})
        except Exception:  # noqa: BLE001
            falhas += 1
        if i % 50 == 0:
            print(f"  {i}/{len(simbolos)} ({falhas} falhas)")
            time.sleep(1)
    df = pd.DataFrame(linhas).drop_duplicates()
    df.to_parquet(Path(a.dados) / "_earnings.parquet")
    print(f"{len(df)} datas de earnings, {df['simbolo'].nunique()} ações, de {df['data'].min()} a {df['data'].max()}; {falhas} falhas")


if __name__ == "__main__":
    main()
