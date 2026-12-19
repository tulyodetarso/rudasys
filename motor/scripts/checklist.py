"""Passa ações pelo checklist completo do Rudá (56 itens) num pregão: o que passou e o que vetou.

    python scripts/checklist.py FLEX SBAC --data 2026-12-18
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rudasys.data.base import padronizar  # noqa: E402
from rudasys.noticias import alertas  # noqa: E402
from rudasys.screener_ruda import ETFS_SETOR, Contexto, _fura_e_volta, avaliar, preparar  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("simbolos", nargs="+")
ap.add_argument("--data", required=True)
ap.add_argument("--dados", default="dados")
a = ap.parse_args()
import yfinance as yf  # noqa: E402

pedir = a.simbolos + sorted(ETFS_SETOR) + ["^GSPC"]
d = yf.download([s.replace(".", "-") for s in pedir], period="8y", auto_adjust=False, actions=False, group_by="ticker", progress=False)
dfs = {s: padronizar(d[s.replace(".", "-")].rename(columns=str.lower).dropna(subset=["close"])) for s in pedir}
u = pd.read_csv(Path(__file__).resolve().parents[1] / "universo" / "sp500.csv")
ef = Path(a.dados) / "_earnings.parquet"
ctx = Contexto(spx=dfs["^GSPC"], etfs={e: dfs[e] for e in ETFS_SETOR}, setor_etf=dict(zip(u["simbolo"], u["etf_setor"])),
               setor=dict(zip(u["simbolo"], u["setor"])), earnings=pd.read_parquet(ef) if ef.exists() else None,
               universo={s: "acao" for s in u["simbolo"]} | {s: "acao" for s in a.simbolos})
t = pd.Timestamp(a.data)
news, _ = alertas(a.simbolos, 5)
for s in a.simbolos:
    x = dfs[s].loc[:t]
    c, v = x["close"], x["volume"]
    u5 = int((c.diff() > 0)[::-1].cummin().sum())
    e5 = c.ewm(span=5, adjust=False).mean().iloc[-1]
    b = x.iloc[-1]
    print(f"\n== {s} ({ctx.setor.get(s)}) fech {c.iloc[-1]:.2f} var {c.pct_change().iloc[-1]*100:+.1f}% | abriu {b.open:.2f} min {b.low:.2f} max {b.high:.2f}"
          f" | volume {v.iloc[-1] / v.iloc[-21:-1].mean():.2f}x | altas seguidas {u5} | EMA5 {'dentro' if b.low <= e5 <= b.high else 'FORA'}"
          f" | vs MM50 {(c.iloc[-1] / c.iloc[-50:].mean() - 1) * 100:+.1f}% vs MM200 {(c.iloc[-1] / c.iloc[-200:].mean() - 1) * 100:+.1f}%"
          f" | notícia: {news.get(s, {}).get('tema', '-')}")
    P = preparar(x, s, "acao", ctx)
    m200 = c.iloc[-200:].mean()
    topo20 = c.iloc[-61:-1].max()
    print(f"   MM200 {m200:.2f} · maior fechamento dos 60 pregões antes {topo20:.2f} · fura e volta em 60 pregões: {_fura_e_volta(P, len(x) - 1)}"
          f" · risco até a mínima do candle {(c.iloc[-1] - b.low) / c.iloc[-1] * 100:.1f}% · espaço até a MM200 {(m200 / c.iloc[-1] - 1) * 100:.1f}%"
          f" · link {news.get(s, {}).get('url', '-')}")
    r = avaliar(x, s, "acao", len(x) - 1, ctx)
    if not r:
        print("   checklist: nenhuma figura pelo screener fiel"); continue
    num = lambda k: "-" if r.get(k) is None else f"{r[k]:.2f}" if isinstance(r[k], (int, float)) else str(r[k])
    print(f"   {r['status'].upper()} · {r['figura']['tipo']} linha {r['figura']['linha']:.2f} · espaço {num('espaco_r')}R · trava {num('trava_1')}")
    print("   VETOS:", " | ".join(r["vetos"]) or "nenhum")
    print("   falhou sem vetar:", " | ".join(i["texto"] for i in r["itens"] if i["passou"] is False and not i["decide"]) or "nada")
print("\nSPX", f"{(dfs['^GSPC'].close.loc[:t].iloc[-1] / dfs['^GSPC'].close.loc[:t].iloc[-200:].mean() - 1) * 100:+.1f}% vs MM200")
