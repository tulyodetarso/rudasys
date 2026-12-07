"""Backtest do caixote + base de treino dos modelos.

    python scripts/backtest_caixote.py --listas universo/sp500.csv universo/exemplos_ouro.csv --desde 2007-01-01

1. Detector GENEROSO: acha todo rompimento de consolidação (bem mais largo que a regra do Rudá),
   para que o modelo veja também os casos que a regra descarta.
2. Para cada rompimento: checklist do Rudá (classe A/B/descartar), a caixa em números (f_*)
   e o resultado em R pelas regras de saída (rudasys/backtest.py) = rótulo do Modelo Resultado.
3. Resumo por classe + Monte Carlo com 2% (A) e 1% (B) de risco.

Saídas: dados/_base_caixote.parquet e dados/_backtest.md
"""
from __future__ import annotations

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rudasys.backtest import ParamsSaida, monte_carlo, resultado, resumo  # noqa: E402
from rudasys.data.store import Armazem  # noqa: E402
from rudasys.setups.caixote import ParamsCaixote, varrer  # noqa: E402
from rudasys.universe import carregar  # noqa: E402

REGRA = ParamsCaixote()  # parâmetros oficiais (calibrados) — decidem a classe A/B
GENEROSO = replace(REGRA, amplitude_max_atr=20.0, tolerancia_toque_atr=0.75, janela_max=250)
CUSTO = {"acao": 0.0005, "forex": 0.0001, "commodity": 0.0003, "indice": 0.0002, "cripto": 0.001}


def processar(args) -> pd.DataFrame:
    ativo, raiz, desde = args
    df = Armazem(raiz).ler(ativo)
    if len(df) < 300:
        return pd.DataFrame()
    df = df[~df.index.duplicated()].sort_index()
    s = varrer(df, usa_volume=ativo.classe.usa_volume, p=GENEROSO, desde=pd.Timestamp(desde))
    if s.empty:
        return s
    # a classe oficial vem da regra calibrada: só vale se a caixa também passa nos limites da regra
    dentro_regra = (s["candles_caixa"] <= REGRA.janela_max) & (s["f_altura_atr"] <= REGRA.amplitude_max_atr)
    s["classe_regra"] = np.where(dentro_regra, s["classe_trade"], "fora_da_regra")
    ps = ParamsSaida(custo_pct=CUSTO[ativo.classe.value])
    pos = {d: i for i, d in enumerate(df.index)}
    res = [resultado(df, pos[r.date], r.entrada, r.stop, r.topo, r.fundo, ps) for r in s.itertuples()]
    out = pd.concat([s.reset_index(drop=True), pd.DataFrame(res)], axis=1)
    out.insert(0, "classe_ativo", ativo.classe.value)
    out.insert(0, "simbolo", ativo.simbolo)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--listas", nargs="+", required=True)
    ap.add_argument("--desde", default="2007-01-01")
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--parte", type=int, default=None, help="processa só a fatia i de --de (para rodar em paralelo)")
    ap.add_argument("--de", type=int, default=1)
    ap.add_argument("--juntar", default=None, help="pasta com _base_parte_*.parquet: junta e gera o relatório")
    a = ap.parse_args()
    if a.juntar:
        partes = sorted(Path(a.juntar).rglob("_base_parte_*.parquet"))
        base = pd.concat([pd.read_parquet(f) for f in partes], ignore_index=True).sort_values("date")
        print(f"{len(partes)} partes juntadas")
        base.to_parquet(Path(a.dados) / "_base_caixote.parquet")
        relatorio(base, a.dados)
        return
    ativos, vistos = [], set()
    for lista in a.listas:
        for at in carregar(lista):
            if at.simbolo not in vistos:
                vistos.add(at.simbolo)
                ativos.append(at)
    if a.parte is not None:
        ativos = ativos[a.parte::a.de]
    print(f"{len(ativos)} ativos")
    partes = []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as ex:
        for i, out in enumerate(ex.map(processar, [(at, a.dados, a.desde) for at in ativos], chunksize=4)):
            if not out.empty:
                partes.append(out)
            if i % 50 == 0:
                print(f"  {i}/{len(ativos)}")
    base = pd.concat(partes, ignore_index=True).sort_values("date")
    if a.parte is not None:
        base.to_parquet(Path(a.dados) / f"_base_parte_{a.parte}.parquet")
        return
    base.to_parquet(Path(a.dados) / "_base_caixote.parquet")
    relatorio(base, a.dados)


def relatorio(base: pd.DataFrame, raiz: str) -> None:

    fechados = base[base["r"].notna() & (base["tipo_saida"] != "em_aberto")]
    md = ["# Backtest do caixote", "",
          f"{len(base)} rompimentos em {base['simbolo'].nunique()} ativos, {base['date'].min().date()} → {base['date'].max().date()}.",
          "Entrada no fechamento do rompimento; saída por stop, alvo 100%, invalidação ou 60 candles. Custos incluídos.",
          "Aviso: universo = S&P 500 ATUAL (viés de sobrevivência; corrige com a Massive).", "",
          "## Por classe da regra do Rudá", "", resumo(base, "classe_regra").to_markdown(floatfmt=".2f"), "",
          "## Por tipo de saída", "", fechados.groupby("tipo_saida")["r"].agg(["count", "mean"]).to_markdown(floatfmt=".2f"), "",
          "## Por ano (trades A e B)", "",
          resumo(fechados[fechados["classe_regra"].isin(["A", "B"])].assign(ano=lambda d: d["date"].dt.year), "ano")
          .to_markdown(floatfmt=".2f"), ""]
    anos = max(1.0, (base["date"].max() - base["date"].min()).days / 365.25)
    md += ["## Monte Carlo (1 ano, 5.000 caminhos)", ""]
    linhas = []
    for classe, risco in (("A", 0.02), ("B", 0.01)):
        r = fechados.loc[fechados["classe_regra"] == classe, "r"].to_numpy()
        tpa = int(round(len(r) / anos))
        if tpa >= 1:
            mc = monte_carlo(r, risco, tpa)
            if mc:
                linhas.append({"classe": classe, **mc})
    if linhas:
        md += [pd.DataFrame(linhas).to_markdown(index=False, floatfmt=".3f"), "",
               "Leitura: trades_por_ano conta TODOS os sinais do universo; na vida real você filtra e opera menos.", ""]
    texto = "\n".join(md)
    Path(raiz, "_backtest.md").write_text(texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(texto)
    print(texto)


if __name__ == "__main__":
    main()
