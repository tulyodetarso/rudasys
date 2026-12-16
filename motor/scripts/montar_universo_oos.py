"""Universos FORA DA AMOSTRA para o teste da caixa A (pré-registro de 15/12/2026).

universo/oos_acoes.csv   — S&P MidCap 400 + S&P SmallCap 600 atuais, SEM nenhuma ação do S&P 500
                           (nenhum desses papéis foi usado para escolher filtro da caixa A).
universo/oos_futuros.csv — futuros e índices que nunca entraram nos testes (secundário, só descritivo).

Fonte: Wikipedia (lista atual -> ainda há viés de sobrevivência; declarado no pré-registro).
"""
from __future__ import annotations

import io

import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 rudasys"}
PAGINAS = {
    "mid400": "https://en.wikipedia.org/wiki/List_of_S%26P_400_companies",
    "small600": "https://en.wikipedia.org/wiki/List_of_S%26P_600_companies",
}
SETOR_ETF = {"Information Technology": "XLK", "Financials": "XLF", "Health Care": "XLV",
             "Consumer Discretionary": "XLY", "Consumer Staples": "XLP", "Energy": "XLE", "Industrials": "XLI",
             "Materials": "XLB", "Utilities": "XLU", "Real Estate": "XLRE", "Communication Services": "XLC"}

# futuros contínuos do Yahoo e índices nunca usados nos testes anteriores
FUTUROS = [
    ("CORN", "commodity", "ZC=F"), ("SOY", "commodity", "ZS=F"), ("WHEAT", "commodity", "ZW=F"),
    ("COPPER", "commodity", "HG=F"), ("PLATINUM", "commodity", "PL=F"), ("PALLADIUM", "commodity", "PA=F"),
    ("BRENT", "commodity", "BZ=F"), ("HEATOIL", "commodity", "HO=F"), ("GASOLINE", "commodity", "RB=F"),
    ("COCOA", "commodity", "CC=F"), ("SUGAR", "commodity", "SB=F"), ("COTTON", "commodity", "CT=F"),
    ("CATTLE", "commodity", "LE=F"), ("HOGS", "commodity", "HE=F"), ("OATS", "commodity", "ZO=F"),
    ("SOYOIL", "commodity", "ZL=F"), ("LUMBER", "commodity", "LBS=F"),
    ("RUT", "indice", "^RUT"), ("DJI", "indice", "^DJI"), ("FTSE", "indice", "^FTSE"),
    ("DAX", "indice", "^GDAXI"), ("HSI", "indice", "^HSI"), ("CAC", "indice", "^FCHI"),
    ("BVSP", "indice", "^BVSP"), ("STOXX50", "indice", "^STOXX50E"),
]


def tabela(url: str) -> pd.DataFrame:
    html = requests.get(url, headers=UA, timeout=30).text
    for t in pd.read_html(io.StringIO(html)):
        cols = [str(c) for c in t.columns]
        sym = next((c for c in cols if "Symbol" in c or "Ticker" in c), None)
        setor = next((c for c in cols if "Sector" in c), None)
        if sym and setor and len(t) > 300:
            return pd.DataFrame({"simbolo": t[sym].astype(str).str.strip(), "setor": t[setor].astype(str)})
    raise SystemExit(f"tabela não encontrada em {url}")


def main() -> None:
    sp500 = set(pd.read_csv("universo/sp500.csv")["simbolo"].astype(str))
    partes = []
    for nome, url in PAGINAS.items():
        t = tabela(url)
        t["origem"] = nome
        print(f"{nome}: {len(t)} ações")
        partes.append(t)
    oos = pd.concat(partes).drop_duplicates("simbolo")
    antes = len(oos)
    oos = oos[~oos["simbolo"].isin(sp500)].sort_values("simbolo")
    print(f"removidas por estarem no S&P 500: {antes - len(oos)}")
    oos["classe"] = "acao"
    oos["etf_setor"] = oos["setor"].map(SETOR_ETF)
    oos[["simbolo", "classe", "setor", "etf_setor", "origem"]].to_csv("universo/oos_acoes.csv", index=False)
    print(f"{len(oos)} ações em universo/oos_acoes.csv")
    pd.DataFrame(FUTUROS, columns=["simbolo", "classe", "simbolo_fonte"]).to_csv("universo/oos_futuros.csv", index=False)
    print(f"{len(FUTUROS)} futuros/índices em universo/oos_futuros.csv")
    # earnings precisa cobrir as duas listas (o arquivo é sobrescrito)
    pd.concat([pd.read_csv("universo/sp500.csv")[["simbolo"]], oos[["simbolo"]]]).drop_duplicates().to_csv(
        "universo/_earnings_todos.csv", index=False)


if __name__ == "__main__":
    main()
