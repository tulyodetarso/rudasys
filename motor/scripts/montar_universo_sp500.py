"""Monta universo/sp500.csv com as ações atuais do S&P 500 (fonte: Wikipedia, com reserva no GitHub).

Aviso: lista ATUAL -> viés de sobrevivência (empresas que saíram do índice ficam de fora).
Isso é corrigido depois com a Massive (inclui deslistadas). Por ora serve para ter volume de caixas.
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 rudasys"}


SETOR_ETF = {"Information Technology": "XLK", "Financials": "XLF", "Health Care": "XLV",
             "Consumer Discretionary": "XLY", "Consumer Staples": "XLP", "Energy": "XLE", "Industrials": "XLI",
             "Materials": "XLB", "Utilities": "XLU", "Real Estate": "XLRE", "Communication Services": "XLC"}


def _tabela(df: pd.DataFrame) -> pd.DataFrame:
    col_setor = next(c for c in df.columns if "Sector" in c)
    return pd.DataFrame({"simbolo": df["Symbol"].astype(str), "setor": df[col_setor].astype(str)})


def da_wikipedia() -> pd.DataFrame:
    html = requests.get("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies", headers=UA, timeout=30).text
    return _tabela(pd.read_html(io.StringIO(html))[0])


def do_github() -> pd.DataFrame:
    url = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
    return _tabela(pd.read_csv(url))


def main() -> None:
    for f in (da_wikipedia, do_github):
        try:
            tab = f()
            if len(tab) > 400:
                break
        except Exception as e:  # noqa: BLE001
            print(f"{f.__name__} falhou: {e}")
    else:
        raise SystemExit("não consegui a lista do S&P 500")
    tab = tab.drop_duplicates("simbolo").sort_values("simbolo")
    tab["classe"] = "acao"
    tab["etf_setor"] = tab["setor"].map(SETOR_ETF)
    tab[["simbolo", "classe", "setor", "etf_setor"]].to_csv("universo/sp500.csv", index=False)
    pd.DataFrame({"simbolo": sorted(SETOR_ETF.values()), "classe": "acao"}).to_csv("universo/etfs_setor.csv", index=False)
    print(f"{len(tab)} ações em universo/sp500.csv; setores: {tab['setor'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
