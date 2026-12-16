"""Pré-registro docs/diagnostico/pre_registro_saidas_2026-12-16.md — mesmos rompimentos, mesmo stop curto, 8 saídas.

    python scripts/testar_saidas.py --dev X/_sinais_screener_dev.parquet --cofre X/_sinais_screener_cofre.parquet
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rudasys.validacao import ic_por_mes  # noqa: E402
from rudasys.primitives.pivots import zigzag  # noqa: E402

CUSTO, HOR, SEED, SORTEIOS = 0.0005, 250, 20261216, 5
SAIDAS = {1: "S1 alvo 1R", 2: "S2 alvo 2R", 3: "S3 alvo 3R", 4: "S4 zero em 1R + alvo 3R", 5: "S5 trailing 2 ATR",
          6: "S6 tempo 10 pregões", 7: "S7 metade em 1R + resto MM20", 8: "S8 alvo 100% da figura"}


@nb.njit(cache=True)
def _custo(ent, px, risco):
    return (ent + px) * CUSTO / risco


@nb.njit(cache=True)
def simular(o, h, l, c, atr, mm20, t, ent, stop0, modo, alvo_fig):
    n = len(c)
    risco = ent - stop0
    if not (risco > 0) or t + 1 >= n:
        return np.nan
    fim = min(t + HOR, n - 1)
    if modo <= 3:
        alvo = ent + modo * risco
    elif modo == 4:
        alvo = ent + 3 * risco
    elif modo == 8:
        alvo = alvo_fig if alvo_fig > ent else np.inf
    else:
        alvo = np.inf
    stop = stop0
    maxc = ent
    zero_armado = False
    meia1 = np.nan          # S7: R da primeira metade
    for i in range(t + 1, fim + 1):
        # stop (pior caso primeiro; gap abaixo -> abertura)
        if o[i] <= stop:
            px = o[i]
            r = (px - ent) / risco - _custo(ent, px, risco)
            return (meia1 + r) / 2 if modo == 7 and meia1 == meia1 else r
        if l[i] <= stop:
            px = stop
            r = (px - ent) / risco - _custo(ent, px, risco)
            return (meia1 + r) / 2 if modo == 7 and meia1 == meia1 else r
        if modo == 7:
            if meia1 != meia1:
                if o[i] >= ent + risco:
                    meia1 = (o[i] - ent) / risco - _custo(ent, o[i], risco)
                elif h[i] >= ent + risco:
                    meia1 = 1.0 - _custo(ent, ent + risco, risco)
            if meia1 == meia1 and c[i] < mm20[i]:
                r = (c[i] - ent) / risco - _custo(ent, c[i], risco)
                return (meia1 + r) / 2
        else:
            if o[i] >= alvo:
                return (o[i] - ent) / risco - _custo(ent, o[i], risco)
            if h[i] >= alvo:
                return (alvo - ent) / risco - _custo(ent, alvo, risco)
        if modo == 6 and i - t >= 10:
            return (c[i] - ent) / risco - _custo(ent, c[i], risco)
        # atualizações que valem a partir do próximo candle
        if modo == 4 and not zero_armado and h[i] >= ent + risco:
            zero_armado = True
            stop = max(stop, ent)
        if modo == 5:
            if c[i] > maxc:
                maxc = c[i]
            stop = max(stop, maxc - 2 * atr[i])
    px = c[fim]
    r = (px - ent) / risco - _custo(ent, px, risco)
    if modo == 7:
        return (meia1 + r) / 2 if meia1 == meia1 else r
    return r


def preparar(df):
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]])))
    atr = pd.Series(tr).rolling(14, min_periods=14).mean().to_numpy()
    mm20 = pd.Series(c).rolling(20, min_periods=20).mean().to_numpy()
    return o, h, l, c, atr, mm20


def carregar(sym, cache={}):
    if sym not in cache:
        arqs = list(Path("dados").glob(f"*/{sym}.parquet"))
        if not arqs:
            cache[sym] = None
        else:
            df = pd.read_parquet(arqs[0]); df = df[df.index.notna()].sort_index()
            cache[sym] = (df.index, preparar(df))
    return cache[sym]


def fundo_anterior(df_l, atr, idx_conf, zp, t, ent):
    """L2: último fundo do zigzag confirmado antes de t e abaixo da entrada, − 0,1 ATR."""
    v = np.where((idx_conf < t) & (zp < ent))[0]
    if not len(v):
        return np.nan
    return float(zp[v[-1]] - 0.1 * atr[t])


STOP = "stop_panico"


def rodar(S: pd.DataFrame, rng) -> pd.DataFrame:
    linhas = []
    for sym, g in S.groupby("simbolo"):
        x = carregar(sym)
        if x is None:
            continue
        idx, arr = x
        pos = {d: i for i, d in enumerate(idx)}
        if STOP == "fundo_anterior":
            df = pd.DataFrame({"open": arr[0], "high": arr[1], "low": arr[2], "close": arr[3]}, index=idx)
            zz = zigzag(df, k=1.5); zz = zz[zz["tipo"] == "fundo"]
            zconf = np.array([pos[d] for d in zz["confirmado_em"]]); zpre = zz["preco"].to_numpy(float)
        n = len(idx)
        for row in g.itertuples():
            t = pos.get(row.date)
            if t is None:
                continue
            st = fundo_anterior(arr[2], arr[4], zconf, zpre, t, row.entrada) if STOP == "fundo_anterior" else getattr(row, STOP)
            if not (st == st and st < row.entrada):
                continue
            af = row.alvo_figura if row.alvo_figura == row.alvo_figura else np.nan
            rs = {m: simular(*arr, t, row.entrada, st, m, af if af == af else -1.0) for m in SAIDAS}
            us = rng.integers(250, n - 2, size=SORTEIOS) if n > 260 else []
            ra = {m: [] for m in SAIDAS}
            for u in us:
                e = arr[3][u]; k = e / row.entrada
                for m in SAIDAS:
                    ra[m].append(simular(*arr, int(u), e, st * k, m, af * k if af == af else -1.0))
            linhas.append({"simbolo": sym, "date": row.date, "risco_pct": (row.entrada - st) / row.entrada, **{f"r{m}": rs[m] for m in SAIDAS},
                           **{f"a{m}": np.nanmean(ra[m]) if len(ra[m]) else np.nan for m in SAIDAS}})
    T = pd.DataFrame(linhas)
    for m in SAIDAS:
        T[f"r{m}"] = T[f"r{m}"].clip(-3, 10); T[f"a{m}"] = T[f"a{m}"].clip(-3, 10)
    return T


def main():
    global STOP
    ap = argparse.ArgumentParser(); ap.add_argument("--dev"); ap.add_argument("--cofre"); ap.add_argument("--saida", default="dados/_saidas.md")
    ap.add_argument("--stop", default="stop_panico", choices=["stop_panico", "stop_estrutura", "fundo_anterior"])
    a = ap.parse_args(); STOP = a.stop
    rng = np.random.default_rng(SEED)
    res = {}
    for nome, arq in (("dev", a.dev), ("cofre", a.cofre)):
        S = pd.read_parquet(arq); S["date"] = pd.to_datetime(S["date"])
        res[nome] = rodar(S, rng)
        res[nome].to_parquet(Path(a.saida).with_name(f"_saidas_{nome}.parquet"))
    md = ["# Mesmo rompimento, mesmo stop curto, 8 saídas (pré-registro 16/12)", "",
          f"Trades: dev {len(res['dev'])}, cofre {len(res['cofre'])}. Stop = {STOP} (intradiário); risco mediano "
          f"{res['dev']['risco_pct'].median():.1%} do preço.", "",
          "| Saída | Dev: R médio | IC95 mês | Acerto | Acaso | Excesso | Cofre: R médio | Cofre: excesso | Vantagem? |",
          "|---|---:|---|---:|---:|---:|---:|---:|---|"]
    for m, rot in SAIDAS.items():
        D, C = res["dev"], res["cofre"]
        r, ac = D[f"r{m}"].dropna(), D[f"a{m}"].mean()
        lo, hi = ic_por_mes(r, D.loc[r.index, "date"])
        rc, acc = C[f"r{m}"].mean(), C[f"a{m}"].mean()
        ok = r.mean() >= 0.20 and lo > 0 and (r.mean() - ac) >= 0.15 and rc > 0 and (rc - acc) > 0
        md.append(f"| {rot} | {r.mean():+.3f} | [{lo:+.2f}; {hi:+.2f}] | {(r > 0).mean():.0%} | {ac:+.3f} | {r.mean() - ac:+.3f} | "
                  f"{rc:+.3f} | {rc - acc:+.3f} | {'SIM' if ok else 'não'} |")
    Path(a.saida).write_text("\n".join(md), encoding="utf-8"); print("\n".join(md))


if __name__ == "__main__":
    main()
