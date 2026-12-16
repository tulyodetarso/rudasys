"""O código vê o que o Rudá vê? Acerto de cada detector contra os casos diários traçados pelo Rudá nas aulas.

Não olha lucro nenhum: só se o detector encontra a MESMA figura (mesmo ativo, rompimento na mesma janela e,
quando o Rudá deu o nível, topo parecido). Critério fixado antes de rodar (16/12/2026):
  - casos: universo/replays_ruda.csv, timeframe diário, compra (direção vazia = compra: são caixas de compra), com data de rompimento, ativo com dados locais;
  - janela: data exata ±5 pregões; data só com mês = o mês inteiro ±5 pregões;
  - nível: |nível do detector / topo do Rudá − 1| <= 7% (só quando o Rudá deu o topo);
  - vale qualquer classe (A, B ou descartar): aqui medimos DETECÇÃO, não a decisão de operar.
Também mede quantos sinais cada detector solta por ativo/ano (um detector que dispara em tudo acerta tudo).

    python scripts/recall_ruda.py
Saída: dados/_recall_ruda.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rudasys.setups.caixa_ruda import varrer_ruda  # noqa: E402
from rudasys.setups.figuras_ruda import varrer_figuras  # noqa: E402
from rudasys.setups.lt_ruda import varrer_lt  # noqa: E402

CLASSES = ["acao", "commodity", "indice", "forex", "cripto"]
FIGURAS = ["retangulo", "triangulo", "bandeira", "cunha", "oco", "vcp"]
TOL_NIVEL = 0.07


def num(x):
    try:
        return float(str(x).replace("~", "").replace(",", ".").strip())
    except ValueError:
        return np.nan


def carregar(sym):
    for c in CLASSES:
        f = Path("dados") / c / f"{sym}.parquet"
        if f.exists():
            df = pd.read_parquet(f)
            return c, df[df.index.notna()].sort_index()
    return None, None


def detectar(df, classe):
    vol = classe in ("acao", "commodity")
    out = {}
    s = varrer_ruda(df, usa_volume=vol, desde=pd.Timestamp("2006-01-01"))
    out["caixa_ruda"] = s.assign(_nivel=s["topo"]) if len(s) else s
    f = varrer_figuras(df, desde="2006-01-01", setups=tuple(FIGURAS))
    for nome in FIGURAS:
        g = f[f["setup"].astype(str).str.startswith(nome)] if len(f) else pd.DataFrame()
        out[nome] = g.assign(_nivel=g["nivel"]) if len(g) else g
    lt = varrer_lt(df, usa_volume=vol, desde="2006-01-01", lados=("compra",))
    if len(lt):
        col = next((c for c in ("nivel", "linha", "topo", "entrada") if c in lt.columns), "entrada")
        out["ltb"] = lt.assign(_nivel=lt[col])
    else:
        out["ltb"] = lt
    return out


def janela(dr: str, idx: pd.DatetimeIndex):
    if len(dr) >= 10:
        d = pd.Timestamp(dr[:10]); i = idx.searchsorted(d)
        return idx[max(0, i - 5)], idx[min(len(idx) - 1, i + 5)]
    ini = pd.Timestamp(dr[:7] + "-01"); fim = ini + pd.offsets.MonthEnd(0)
    i, j = idx.searchsorted(ini), idx.searchsorted(fim)
    return idx[max(0, i - 5)], idx[min(len(idx) - 1, j + 5)]


def main() -> None:
    r = pd.read_csv("universo/replays_ruda.csv")
    r = r[r["timeframe"].astype(str).str.startswith("1D") & (r["direcao"].fillna("compra") == "compra") & r["data_rompimento"].notna()]
    casos, cache, anos = [], {}, {}
    for x in r.itertuples():
        classe, df = carregar(x.ativo)
        if df is None:
            continue
        if x.ativo not in cache:
            cache[x.ativo] = detectar(df, classe)
            anos[x.ativo] = (df.index[-1] - max(df.index[0], pd.Timestamp("2006-01-01"))).days / 365.25
        ini, fim = janela(str(x.data_rompimento), df.index)
        topo = num(x.topo)
        linha = {"aula": x.aula, "minuto": x.minuto, "ativo": x.ativo, "setup_ruda": x.setup,
                 "rompimento": x.data_rompimento, "topo_ruda": topo}
        for det, s in cache[x.ativo].items():
            if s is None or s.empty:
                linha[det] = 0; linha[det + "_nivel"] = 0; linha[det + "_op"] = 0; linha[det + "_acaso"] = 0.0; continue
            w = s[(s["date"] >= ini) & (s["date"] <= fim)]
            linha[det] = int(len(w) > 0)
            linha[det + "_op"] = int(len(w) > 0 and bool((w["classe_trade"] != "descartar").any()))
            # acaso: fração de janelas do mesmo tamanho, em qualquer ponto da história, que teriam algum sinal
            dd = s["date"].sort_values().to_numpy()
            idx = df.index[df.index >= "2006-01-01"]
            lar = (fim - ini).days
            ini_r = idx[::5]
            k = np.searchsorted(dd, ini_r.to_numpy()); k2 = np.searchsorted(dd, (ini_r + pd.Timedelta(days=lar)).to_numpy(), side="right")
            linha[det + "_acaso"] = float(np.mean(k2 > k))
            linha[det + "_nivel"] = int(len(w) > 0 and np.isfinite(topo) and
                                        bool((abs(w["_nivel"].astype(float) / topo - 1) <= TOL_NIVEL).any()))
        casos.append(linha)
    C = pd.DataFrame(casos)
    dets = list(next(iter(cache.values())).keys())
    C["qualquer"] = C[dets].max(axis=1)
    tem_topo = C["topo_ruda"].notna()
    md = ["# O código vê o que o Rudá vê? (16/12/2026)", "",
          f"Casos diários de compra do Rudá com data de rompimento e dados locais: **{len(C)}** "
          f"({tem_topo.sum()} com topo informado). Critério fixado no cabeçalho de scripts/recall_ruda.py.", "",
          "| Detector | Acha na janela | Por acaso | Acima do acaso | Topo parecido (±7%) | Acha e não descarta | Sinais por ativo/ano |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    total_anos = sum(anos.values())
    for d in dets + ["qualquer"]:
        n_sinais = sum(len(cache[a][d]) for a in cache if d in cache[a] and cache[a][d] is not None) if d != "qualquer" else np.nan
        nv = C.loc[tem_topo, d + "_nivel"].mean() if d != "qualquer" else C.loc[tem_topo, [x + "_nivel" for x in dets]].max(axis=1).mean()
        ac = C[d + "_acaso"].mean() if d != "qualquer" else np.nan
        op = C[d + "_op"].mean() if d != "qualquer" else np.nan
        md.append(f"| {d} | {C[d].mean():.0%} ({C[d].sum()}/{len(C)}) | {ac:.0%} | {C[d].mean() - ac:+.0%} | {nv:.0%} | {op:.0%} | "
                  f"{(n_sinais / total_anos) if d != 'qualquer' else float('nan'):.2f} |")
    md += ["", "## Por tipo de figura do Rudá (acha na janela)", "",
           "| Figura do Rudá | Casos | " + " | ".join(dets) + " |", "|---|---:|" + "---:|" * len(dets)]
    for st, g in C.groupby("setup_ruda"):
        md.append(f"| {st} | {len(g)} | " + " | ".join(f"{g[d].mean():.0%}" for d in dets) + " |")
    md += ["", "## Casos que NENHUM detector encontra", ""]
    for x in C[C["qualquer"] == 0].itertuples():
        md.append(f"- A{x.aula} {x.minuto} · {x.ativo} · {x.setup_ruda} · rompimento {x.rompimento} · topo {x.topo_ruda}")
    Path("dados/_recall_ruda.md").write_text("\n".join(md), encoding="utf-8")
    C.to_csv("dados/_recall_ruda.csv", index=False)
    print("\n".join(md))


if __name__ == "__main__":
    main()
