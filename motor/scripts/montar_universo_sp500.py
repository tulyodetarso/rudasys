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


def da_wikipedia() -> list[str]:
    html = requests.get("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies", headers=UA, timeout=30).text
    return pd.read_html(io.StringIO(html))[0]["Symbol"].astype(str).tolist()


def do_github() -> list[str]:
    url = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
    return pd.read_csv(url)["Symbol"].astype(str).tolist()


def main() -> None:
    for f in (da_wikipedia, do_github):
        try:
            simbolos = f()
            if len(simbolos) > 400:
                break
        except Exception as e:  # noqa: BLE001
            print(f"{f.__name__} falhou: {e}")
    else:
        raise SystemExit("não consegui a lista do S&P 500")
    df = pd.DataFrame({"simbolo": sorted(set(simbolos)), "classe": "acao"})
    Path("universo/sp500.csv").write_text(df.to_csv(index=False))
    print(f"{len(df)} ações em universo/sp500.csv")


if __name__ == "__main__":
    main()
