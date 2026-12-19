"""Confere se a chave do Tiingo serve para a rodada das 17h20: lote grande, campos, horário e diferença para o Yahoo.

Não imprime preços: o repositório é público e o plano grátis do Tiingo é só para uso próprio.
"""
import os
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rodada_agora import baixar  # noqa: E402

SIMB = ("AAPL MSFT NVDA AMZN BRK-B VRSN UHS FLEX AKAM FTNT SBAC VST NFLX T SOLV TXN GNRC MNST GM IBKR KR VZ CEG ISRG WELL HCA DG GEV "
        "TMO ABT AME VRT HUM ZBRA IDXX OKTA VTR NUE DPZ BIIB").split()
cab = {"Authorization": f"Token {os.environ['TIINGO_TOKEN'].strip()}"}


def pedir(nome, url, **p):
    try:
        r = requests.get(url, params=p, headers=cab, timeout=40)
    except requests.RequestException as e:
        print(f"{nome}: falha de rede {type(e).__name__}"); return []
    print(f"{nome}: HTTP {r.status_code}, {len(r.content) // 1024} KB")
    if not r.ok:
        print("   ", r.text[:200]); return []
    j = r.json()
    return j if isinstance(j, list) else []


yahoo = {s: float(d["close"].iloc[-1]) for s, d in baixar(SIMB).items()}
for nome, url in (("consolidado", "https://api.tiingo.com/tiingo/equity/intraday/"), ("iex", "https://api.tiingo.com/iex/")):
    d = pedir(nome, url, tickers=",".join(s.lower() for s in SIMB))
    if not d:
        continue
    print("   campos:", sorted(d[0]))
    achou = {str(x.get("ticker", "")).upper().replace(".", "-"): x for x in d}
    print(f"   ações: {len(achou)} de {len(SIMB)}; faltaram: {[s for s in SIMB if s not in achou]}")
    print("   horários:", sorted({str(x.get("timestamp", ""))[:16] for x in d})[-3:])
    dif = pd.Series({s: abs(float(x["tngoLast"]) / yahoo[s] - 1) * 100 for s, x in achou.items() if x.get("tngoLast") and s in yahoo})
    print(f"   diferença para o fechamento do Yahoo: mediana {dif.median():.2f}%, maior {dif.max():.2f}% ({len(dif)} ações)")
