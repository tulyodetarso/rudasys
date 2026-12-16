"""Os 3 setups do Kullamägi — pré-registro docs/diagnostico/pre_registro_kullamagi_2026-12-16.md.

    python scripts/kk_setups.py --parte 0 --de 5        # varre 1/5 do universo -> dados/_kk_parte0de5.parquet
    python scripts/kk_setups.py --juntar --de 5          # junta e escreve dados/_kk.md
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

CUSTO, HOR, SEED, SORT = 0.001, 250, 20261216, 5
COFRE = pd.Timestamp("2025-01-01")
INICIO = pd.Timestamp("2008-01-01")


@nb.njit(cache=True)
def sair(o, h, l, c, mm10, t, ent, stop0, lado):
    """lado=+1 compra, −1 venda. Entrada no dia t (o stop só vale de t+1). Metade no fechamento do 3º pregão,
    stop da outra metade vai para a entrada; ela sai no 1º fechamento além da MM10."""
    n = len(c)
    risco = (ent - stop0) * lado
    if not (risco > 0) or t + 1 >= n:
        return np.nan
    stop = stop0
    meia = np.nan
    fim = min(t + HOR, n - 1)
    for i in range(t + 1, fim + 1):
        if lado > 0:
            if o[i] <= stop:
                px = o[i]
            elif l[i] <= stop:
                px = stop
            else:
                px = np.nan
        else:
            if o[i] >= stop:
                px = o[i]
            elif h[i] >= stop:
                px = stop
            else:
                px = np.nan
        if px == px:
            r = (px - ent) * lado / risco - (ent + px) * CUSTO / risco
            return (meia + r) / 2 if meia == meia else r
        if meia != meia and i - t >= 3:
            meia = (c[i] - ent) * lado / risco - (ent + c[i]) * CUSTO / risco
            stop = ent
            continue
        if meia == meia and ((lado > 0 and c[i] < mm10[i]) or (lado < 0 and c[i] > mm10[i])):
            r = (c[i] - ent) * lado / risco - (ent + c[i]) * CUSTO / risco
            return (meia + r) / 2
    r = (c[fim] - ent) * lado / risco - (ent + c[fim]) * CUSTO / risco
    return (meia + r) / 2 if meia == meia else r


def indicadores(df):
    o, h, l, c, v = (df[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    s = lambda x, n: pd.Series(x).rolling(n, min_periods=n).mean().to_numpy()
    adr = s(h / l - 1, 20)
    dvol = s(c * v, 20)
    mm10, mm20, mm50 = s(c, 10), s(c, 20), s(c, 50)
    vm50 = s(v, 50)
    return o, h, l, c, v, adr, dvol, mm10, mm20, mm50, vm50


def varrer_ativo(sym, df, rng):
    o, h, l, c, v, adr, dvol, mm10, mm20, mm50, vm50 = indicadores(df)
    n = len(c)
    idx = df.index
    t0 = max(110, int(idx.searchsorted(INICIO)))
    out = []
    # dias "fortes" (para o controle C2), medidos até t−1
    forte = np.zeros(n, bool)
    for t in range(t0, n):
        a = t - 1
        if adr[a] >= 0.05 and c[a] > mm50[a] and c[a] >= 1.30 * np.min(c[a - 60:a]):
            forte[t] = True
    dias_fortes = np.where(forte)[0]
    for t in range(t0, n - 1):
        a = t - 1
        if not (dvol[a] >= 3e6 and c[a] >= 5):
            continue
        # ---------------- BO
        if adr[a] >= 0.05 and c[a] > mm50[a] and mm10[a] > mm20[a]:
            jan = c[t - 40:t - 9]                       # pico entre t−40 e t−10
            p_rel = int(np.argmax(jan)); p = t - 40 + p_rel; pico = c[p]
            base = np.min(c[max(0, p - 60):p]) if p > 0 else np.nan
            if pico >= 1.30 * base and 10 <= t - p <= 40 and np.max(c[p + 1:t]) <= pico:
                hi10, lo10 = np.max(h[t - 10:t]), np.min(l[t - 10:t])
                if (hi10 - lo10) / lo10 <= 3 * adr[a] and np.min(l[t - 5:t]) > np.min(l[t - 10:t - 5]):
                    piv = hi10
                    if h[t] > piv:
                        ent = max(o[t], piv) * 1.0001
                        st = l[t]
                        risco_adr = (ent - st) / ent / adr[a]
                        if 0.1 <= risco_adr <= 1.0:
                            out.append(("BO", t, ent, st, +1))
        # ---------------- EP
        if o[t] >= 1.10 * c[a] and vm50[a] > 0 and v[t] >= 3 * vm50[a] and c[t] > o[t] and c[t] > l[t]:
            out.append(("EP", t, c[t], l[t], +1))
        # ---------------- short parabólico
        if t >= 7 and c[a] >= 1.50 * c[t - 6] and c[a] > c[a - 1] > c[a - 2] > c[a - 3] and c[t] < l[a] and h[t] > c[t]:
            out.append(("PS", t, c[t], h[t], -1))
    linhas = []
    for st_nome, t, ent, st, lado in out:
        r = sair(o, h, l, c, mm10, t, ent, st, lado)
        pct = (ent - st) / ent
        c1 = [sair(o, h, l, c, mm10, int(u), c[int(u)], c[int(u)] * (1 - pct), lado)
              for u in rng.integers(110, n - 2, size=SORT)]
        c2 = ([sair(o, h, l, c, mm10, int(u), c[int(u)], c[int(u)] * (1 - pct), lado)
               for u in rng.choice(dias_fortes[dias_fortes < n - 2], size=SORT)] if lado > 0 and (dias_fortes < n - 2).sum() >= 5 else [])
        linhas.append({"simbolo": sym, "setup": st_nome, "date": idx[t], "entrada": ent, "stop": st, "lado": lado,
                       "risco_pct": pct * lado, "r": r, "c1": np.nanmean(c1) if c1 else np.nan,
                       "c2": np.nanmean(c2) if len(c2) else np.nan})
    return linhas


def universo():
    u = pd.concat([pd.read_csv("universo/sp500.csv")[["simbolo"]], pd.read_csv("universo/oos_acoes.csv")[["simbolo"]]])
    return sorted(set(u["simbolo"].astype(str)))


def varrer_parte(parte, de):
    rng = np.random.default_rng(SEED + parte)
    linhas = []
    for k, sym in enumerate(universo()):
        if k % de != parte:
            continue
        f = Path("dados/acao") / f"{sym}.parquet"
        if not f.exists():
            continue
        df = pd.read_parquet(f); df = df[df.index.notna()].sort_index()
        df = df[~df.index.duplicated()]
        if len(df) < 300 or not {"open", "high", "low", "close", "volume"} <= set(df.columns):
            continue
        linhas += varrer_ativo(sym, df, rng)
        if k % 100 == parte:
            print(f"[{parte}/{de}] {k} {sym} sinais={len(linhas)}", flush=True)
    return pd.DataFrame(linhas)


def relatorio(T: pd.DataFrame) -> str:
    T = T[np.isfinite(T["r"])].copy()
    for col in ("r", "c1", "c2"):
        T[col] = T[col].clip(-3, 10)
    md = ["# Os 3 setups do Kullamägi — resultado (pré-registro 16/12)", "",
          f"Trades com resultado: {len(T)}. Universo: S&P 500 + 999 mid/small caps. Dev 2008–2024; cofre 2025–2026.", ""]
    nomes = {"BO": "Rompimento (BO)", "EP": "Episodic Pivot (EP)", "PS": "Short parabólico"}
    md += ["| Setup | Período | Trades | Acerto | R médio | IC95 mês | Sem 5 maiores | Acaso qualquer dia (C1) | Acaso dias fortes (C2) | Excesso | Risco mediano |",
           "|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|"]
    veredito = {}
    for s in ("BO", "EP", "PS"):
        for per, g in (("dev", T[(T.setup == s) & (T.date < COFRE)]), ("cofre", T[(T.setup == s) & (T.date >= COFRE)])):
            if g.empty:
                md.append(f"| {nomes[s]} | {per} | 0 | — | — | — | — | — | — | — | — |"); continue
            r = g["r"]; lo, hi = ic_por_mes(r, g["date"]) if g["date"].dt.to_period("M").nunique() >= 8 else (np.nan, np.nan)
            top5 = r.sort_values(ascending=False).iloc[5:].mean() if len(r) > 5 else np.nan
            ctrl = g["c2"].mean() if s in ("BO", "EP") else g["c1"].mean()
            exc = r.mean() - ctrl
            md.append(f"| {nomes[s]} | {per} | {len(g)} | {(r > 0).mean():.0%} | {r.mean():+.3f} | [{lo:+.2f}; {hi:+.2f}] | "
                      f"{top5:+.3f} | {g['c1'].mean():+.3f} | {g['c2'].mean():+.3f} | {exc:+.3f} | {g['risco_pct'].median():.1%} |")
            veredito[(s, per)] = (r.mean(), lo, top5, exc)
    md += ["", "## Critério", ""]
    for s in ("BO", "EP", "PS"):
        d, cf = veredito.get((s, "dev")), veredito.get((s, "cofre"))
        if d is None:
            md.append(f"- {nomes[s]}: sem trades"); continue
        ok = d[0] >= 0.20 and d[1] > 0 and d[2] > 0 and d[3] >= 0.15 and cf is not None and cf[0] > 0 and cf[3] > 0
        md.append(f"- {nomes[s]}: R≥0,20 {'✓' if d[0] >= 0.20 else '✗'} · IC>0 {'✓' if d[1] > 0 else '✗'} · sem 5 maiores>0 "
                  f"{'✓' if d[2] > 0 else '✗'} · excesso≥0,15 {'✓' if d[3] >= 0.15 else '✗'} · cofre "
                  f"{'✓' if cf is not None and cf[0] > 0 and cf[3] > 0 else '✗'} → **{'APROVADO' if ok else 'REPROVADO'}**")
    md += ["", "## R médio por ano (dev + cofre)", "", "| Ano | BO | EP | Short |", "|---|---:|---:|---:|"]
    for ano in range(2008, 2027):
        x = T[T.date.dt.year == ano]
        cel = lambda s: f"{x[x.setup == s]['r'].mean():+.2f} ({(x.setup == s).sum()})" if (x.setup == s).any() else "—"
        md.append(f"| {ano} | {cel('BO')} | {cel('EP')} | {cel('PS')} |")
    return "\n".join(md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parte", type=int); ap.add_argument("--de", type=int, default=5); ap.add_argument("--juntar", action="store_true")
    a = ap.parse_args()
    if a.juntar:
        T = pd.concat([pd.read_parquet(f"dados/_kk_parte{i}de{a.de}.parquet") for i in range(a.de)], ignore_index=True)
        T["date"] = pd.to_datetime(T["date"])
        T.to_parquet("dados/_kk_trades.parquet")
        md = relatorio(T); Path("dados/_kk.md").write_text(md, encoding="utf-8"); print(md)
    else:
        T = varrer_parte(a.parte, a.de)
        T.to_parquet(f"dados/_kk_parte{a.parte}de{a.de}.parquet")
        print("trades:", len(T), T["setup"].value_counts().to_dict() if len(T) else {})


if __name__ == "__main__":
    main()
