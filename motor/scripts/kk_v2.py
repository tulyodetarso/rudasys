"""Rompimento do Kullamägi v2 (pré-registro docs/diagnostico/pre_registro_kk_v2_2026-12-16.md).

    python scripts/kk_v2.py      # um job só (o ranking de força precisa de todo o universo junto)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kk_setups import CUSTO, COFRE, INICIO, SEED, SORT, indicadores, sair, universo  # noqa: E402
from rudasys.validacao import ic_por_mes  # noqa: E402


def carregar_todos():
    D = {}
    for sym in universo():
        f = Path("dados/acao") / f"{sym}.parquet"
        if not f.exists():
            continue
        df = pd.read_parquet(f); df = df[df.index.notna()].sort_index(); df = df[~df.index.duplicated()]
        if len(df) >= 300 and {"open", "high", "low", "close", "volume"} <= set(df.columns):
            D[sym] = df
    return D


def ranking(D):
    """Percentil (0–1) de cada ação, por dia, no retorno de 21/63/126 pregões; devolve o máximo dos três."""
    C = pd.DataFrame({s: d["close"] for s, d in D.items()}).sort_index()
    pct = None
    for n in (21, 63, 126):
        r = C / C.shift(n) - 1
        p = r.rank(axis=1, pct=True)
        pct = p if pct is None else np.fmax(pct, p)
    return pct


def mercado_ok():
    ndx = pd.read_parquet("dados/indice/NDX.parquet")["close"].dropna().sort_index()
    m10, m20 = ndx.rolling(10).mean(), ndx.rolling(20).mean()
    return ((m10 > m20) & (m10 > m10.shift(1)) & (m20 > m20.shift(1)))


def main():
    D = carregar_todos()
    print("ativos:", len(D), flush=True)
    P = ranking(D)
    M = mercado_ok()
    rng = np.random.default_rng(SEED)
    linhas = []
    for k, (sym, df) in enumerate(D.items()):
        o, h, l, c, v, adr, dvol, mm10, mm20, mm50, vm50 = indicadores(df)
        idx = df.index; n = len(c)
        top = P[sym].reindex(idx).to_numpy() >= 0.98
        mk = M.reindex(idx).fillna(False).to_numpy(bool)
        t0 = max(130, int(idx.searchsorted(INICIO)))
        # dias elegíveis para o controle C3 (filtros 1 e 2 em t−1)
        eleg = np.array([t for t in range(t0, n - 2) if top[t - 1] and mk[t - 1]], dtype=int)
        for t in range(t0, n - 1):
            a = t - 1
            if not (top[a] and mk[a] and dvol[a] >= 3e6 and c[a] >= 5):
                continue
            if not (adr[a] >= 0.05 and c[a] > mm50[a] and mm10[a] > mm20[a]):
                continue
            jan = c[t - 40:t - 9]; p = t - 40 + int(np.argmax(jan)); pico = c[p]
            base = np.min(c[max(0, p - 60):p]) if p > 0 else np.nan
            if not (pico >= 1.30 * base and 10 <= t - p <= 40 and np.max(c[p + 1:t]) <= pico):
                continue
            hi10, lo10 = np.max(h[t - 10:t]), np.min(l[t - 10:t])
            if not ((hi10 - lo10) / lo10 <= 3 * adr[a] and np.min(l[t - 5:t]) > np.min(l[t - 10:t - 5]) and h[t] > hi10):
                continue
            ent = max(o[t], hi10) * 1.0001; st = l[t]
            if not (0.1 <= (ent - st) / ent / adr[a] <= 1.0):
                continue
            r_ot = sair(o, h, l, c, mm10, t, ent, st, 1)
            risco = ent - st
            r_pe = (-1.0 - (ent + st) * CUSTO / risco) if c[t] < ent else r_ot
            pct = (ent - st) / ent
            c3 = [sair(o, h, l, c, mm10, int(u), c[int(u)], c[int(u)] * (1 - pct), 1)
                  for u in (rng.choice(eleg, size=SORT) if len(eleg) >= 5 else [])]
            linhas.append({"simbolo": sym, "date": idx[t], "entrada": ent, "stop": st, "risco_pct": pct,
                           "fechou_abaixo": bool(c[t] < ent), "r_otimista": r_ot, "r_pessimista": r_pe,
                           "c3": np.nanmean(c3) if c3 else np.nan})
        if k % 200 == 0:
            print(k, sym, len(linhas), flush=True)
    T = pd.DataFrame(linhas)
    if T.empty:
        Path("dados/_kk_v2.md").write_text("# KK v2\n\nNenhum trade.", encoding="utf-8"); print("nenhum trade"); return
    T["date"] = pd.to_datetime(T["date"])
    for col in ("r_otimista", "r_pessimista", "c3"):
        T[col] = T[col].clip(-3, 10)
    T.to_parquet("dados/_kk_v2_trades.parquet")
    md = ["# Rompimento do Kullamägi v2 — filtro Nasdaq + top 2% (pré-registro 16/12)", "",
          f"Trades: {len(T)} · fecharam abaixo da entrada no dia: {T['fechou_abaixo'].mean():.0%}", "",
          "| Cenário | Período | Trades | Acerto | R médio | IC95 mês | Sem 5 maiores | Acaso C3 | Excesso |",
          "|---|---|---:|---:|---:|---|---:|---:|---:|"]
    ok = {}
    for cen in ("r_otimista", "r_pessimista"):
        for per, g in (("dev", T[T.date < COFRE]), ("cofre", T[T.date >= COFRE])):
            g = g[np.isfinite(g[cen])]
            if g.empty:
                md.append(f"| {cen[2:]} | {per} | 0 | | | | | | |"); ok[(cen, per)] = None; continue
            r = g[cen]
            lo, hi = ic_por_mes(r, g["date"]) if g["date"].dt.to_period("M").nunique() >= 8 else (np.nan, np.nan)
            t5 = r.sort_values(ascending=False).iloc[5:].mean() if len(r) > 5 else np.nan
            ex = r.mean() - g["c3"].mean()
            md.append(f"| {cen[2:]} | {per} | {len(g)} | {(r > 0).mean():.0%} | {r.mean():+.3f} | [{lo:+.2f}; {hi:+.2f}] | "
                      f"{t5:+.3f} | {g['c3'].mean():+.3f} | {ex:+.3f} |")
            ok[(cen, per)] = (r.mean(), lo, t5, ex)
    def passa(cen):
        d, cf = ok.get((cen, "dev")), ok.get((cen, "cofre"))
        return bool(d and cf and d[0] >= 0.20 and d[1] > 0 and d[2] > 0 and d[3] >= 0.15 and cf[0] > 0 and cf[3] > 0)
    v = "APROVADO" if passa("r_pessimista") else ("INCONCLUSIVO (decide o teste com dados de minuto)" if passa("r_otimista") else "REPROVADO")
    md += ["", f"Otimista passa: {passa('r_otimista')} · Pessimista passa: {passa('r_pessimista')}", "", f"**Veredito: {v}**",
           "", "## Por ano (otimista / pessimista, n)", "", "| Ano | Otimista | Pessimista | n |", "|---|---:|---:|---:|"]
    for ano in range(2008, 2027):
        x = T[T.date.dt.year == ano]
        if len(x):
            md.append(f"| {ano} | {x['r_otimista'].mean():+.2f} | {x['r_pessimista'].mean():+.2f} | {len(x)} |")
    Path("dados/_kk_v2.md").write_text("\n".join(md), encoding="utf-8"); print("\n".join(md))


if __name__ == "__main__":
    main()
