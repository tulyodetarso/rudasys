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

from rudasys.backtest import (ParamsGestao, ParamsGestao2, ParamsSaida, gestao, gestao2, monte_carlo,  # noqa: E402
                              resultado, resumo)
from rudasys.data.base import Ativo, Classe  # noqa: E402
from rudasys.indicators import adicionar_padrao  # noqa: E402
from rudasys.primitives.pivots import zigzag  # noqa: E402
from rudasys.data.store import Armazem  # noqa: E402
from rudasys.setups.caixote import ParamsCaixote, varrer  # noqa: E402
from rudasys.setups.ltb import varrer_ltb  # noqa: E402
from rudasys.setups.lt_ruda import varrer_lt, simular_lt  # noqa: E402
from rudasys.setups.figuras_ruda import varrer_figuras  # noqa: E402
from rudasys.setups.comum import simular as simular_fig  # noqa: E402
from rudasys.setups.caixa_ruda import varrer_ruda  # noqa: E402
from rudasys.backtest import ParamsGestao3, gestao3  # noqa: E402
from rudasys.universe import carregar  # noqa: E402

REGRA = ParamsCaixote()  # parâmetros oficiais (calibrados) — decidem a classe A/B
GENEROSO = replace(REGRA, amplitude_max_atr=20.0, tolerancia_toque_atr=0.75, janela_max=250)
def _mercado() -> dict:
    spx = Armazem("dados").ler(Ativo(simbolo="SPX", classe=Classe.INDICE))
    if spx.empty:
        return {}
    c = spx["close"]
    m200, m50 = c.rolling(200).mean(), c.rolling(50).mean()
    ok = (c > m200) & (m50 > m50.shift(10))
    return ok.to_dict()


MERCADO = _mercado()


def _earnings() -> dict:
    f = Path("dados") / "_earnings.parquet"
    if not f.exists():
        return {}
    e = pd.read_parquet(f)
    return {k: np.sort(g["data"].to_numpy()) for k, g in e.groupby("simbolo")}


EARNINGS = _earnings()
CUSTO = {"acao": 0.0005, "forex": 0.0001, "commodity": 0.0003, "indice": 0.0002, "cripto": 0.001}


def processar(args) -> pd.DataFrame:
    ativo, raiz, desde, setup = (*args, "caixote")[:4] if len(args) == 3 else args
    df = Armazem(raiz).ler(ativo)
    if len(df) < 300:
        return pd.DataFrame()
    df = df[~df.index.duplicated()].sort_index()
    if setup == "ruda":
        earn = EARNINGS.get(ativo.simbolo)
        s = varrer_ruda(df, usa_volume=ativo.classe.usa_volume, desde=pd.Timestamp(desde), earnings=earn)
        if s.empty:
            return s
        s["classe_regra"] = s["classe_trade"]
        dfi = adicionar_padrao(df)
        pos = {d: i for i, d in enumerate(dfi.index)}
        zf = zigzag(dfi, k=1.0)
        zf = zf[zf["tipo"] == "fundo"]
        fp2 = zf["preco"].to_numpy(dtype=float)
        cp2 = np.array([pos[d] for d in zf["confirmado_em"]], dtype=float)
        custo = CUSTO[ativo.classe.value]
        ps = ParamsSaida(custo_pct=custo)
        linhas = []
        for r in s.itertuples():
            ti = pos[r.date]
            fixo = resultado(df, ti, r.entrada, r.stop, r.topo, r.fundo, ps)
            v = {}
            for nome, prm in (("g", ParamsGestao3(trailing="ema5", custo_pct=custo)),
                              ("gi", ParamsGestao3(trailing="pivo", custo_pct=custo)),
                              ("gp", ParamsGestao3(trailing="ema5", piramidar=True, custo_pct=custo))):
                gg = gestao3(dfi, ti, r.entrada, r.stop, r.panico, fp2, cp2, earn, prm)
                v[f"{nome}_r"], v[f"{nome}_tipo"], v[f"{nome}_dias"] = gg["g3_r"], gg["g3_tipo"], gg.get("g3_dias")
            linhas.append({**fixo, **v})
        lin = pd.DataFrame(linhas)
        lin = lin.drop(columns=[c for c in lin.columns if c in s.columns])  # "alvo" já vem no sinal (v5)
        out = pd.concat([s.reset_index(drop=True), lin], axis=1)
        out["mercado_favor"] = out["date"].map(MERCADO).astype(float)
        out.insert(0, "classe_ativo", ativo.classe.value)
        out.insert(0, "simbolo", ativo.simbolo)
        return out
    if setup in ("figuras", "retangulo"):
        earn = EARNINGS.get(ativo.simbolo)
        quais = ("retangulo",) if setup == "retangulo" else ("triangulo", "bandeira", "cunha", "oco", "pullback")
        s = varrer_figuras(df, desde=pd.Timestamp(desde), earnings=earn, setups=quais)
        if s.empty:
            return s
        custo = CUSTO[ativo.classe.value]
        e5 = df["close"].ewm(span=5, adjust=False).mean().to_numpy()
        linhas = []
        for r in s.to_dict("records"):
            ob = r.get("obstaculo"); ob = ob if ob is not None and pd.notna(ob) else None
            a1 = r.get("alvo1"); a1 = a1 if a1 is not None and pd.notna(a1) else ob
            af = r.get("alvo_figura"); af = af if af is not None and pd.notna(af) else None
            gp = r.get("gatilho_protege"); gp = gp if gp is not None and pd.notna(gp) else a1
            intr = r["setup"] == "pullback"
            v = {}
            for nome, alvo, modo, gat in (("r", a1, "alvo", None), ("r_figura", af, "alvo", None), ("r_protege", a1, "protege", gp)):
                x = simular_fig(df, r["t"], r["entrada"], r["stop"], alvo, modo, custo=custo, ema5=e5,
                                gatilho_protege=gat, entrada_intradia=intr)
                v[nome], v["tipo_" + nome], v["dias_" + nome] = x["r"], x["tipo"], x["dias"]
            linhas.append(v)
        out = pd.concat([s.reset_index(drop=True), pd.DataFrame(linhas)], axis=1)
        out["classe_regra"] = out["classe_trade"]
        out["mercado_favor"] = out["date"].map(MERCADO).astype(float)
        out.insert(0, "classe_ativo", ativo.classe.value)
        out.insert(0, "simbolo", ativo.simbolo)
        return out
    if setup == "lt":
        earn = EARNINGS.get(ativo.simbolo)
        s = varrer_lt(df, usa_volume=ativo.classe.usa_volume, desde=pd.Timestamp(desde), earnings=earn)
        if s.empty:
            return s
        custo = CUSTO[ativo.classe.value]
        e5 = df["close"].ewm(span=5, adjust=False).mean().to_numpy()
        linhas = []
        for r in s.itertuples():
            ob = r.obstaculo if pd.notna(r.obstaculo) else None
            v = {}
            for modo in ("alvo", "protege", "ema5"):
                x = simular_lt(df, r.t, r.direcao, r.entrada, r.stop, ob, modo, custo=custo, ema5=e5)
                v["r" if modo == "alvo" else f"r_{modo}"] = x["r"]
                v["tipo_saida" if modo == "alvo" else f"tipo_{modo}"] = x["tipo"]
                v["dias" if modo == "alvo" else f"dias_{modo}"] = x["dias"]
            linhas.append(v)
        out = pd.concat([s.reset_index(drop=True), pd.DataFrame(linhas)], axis=1)
        out["classe_regra"] = out["classe_trade"]
        out["mercado_favor"] = out["date"].map(MERCADO).astype(float)
        out.insert(0, "classe_ativo", ativo.classe.value)
        out.insert(0, "simbolo", ativo.simbolo)
        return out
    if setup == "ltb":
        s = varrer_ltb(df, usa_volume=ativo.classe.usa_volume, desde=pd.Timestamp(desde))
        if s.empty:
            return s
        s["classe_regra"] = s["classe_trade"]
    else:
        s = varrer(df, usa_volume=ativo.classe.usa_volume, p=GENEROSO, desde=pd.Timestamp(desde))
        if s.empty:
            return s
        # a classe oficial vem da regra calibrada: só vale se a caixa também passa nos limites da regra
        dentro_regra = (s["candles_caixa"] <= REGRA.janela_max) & (s["f_altura_atr"] <= REGRA.amplitude_max_atr)
        s["classe_regra"] = np.where(dentro_regra, s["classe_trade"], "fora_da_regra")
    ps = ParamsSaida(custo_pct=CUSTO[ativo.classe.value])
    pos = {d: i for i, d in enumerate(df.index)}
    res = [resultado(df, pos[r.date], r.entrada, r.stop, r.topo, r.fundo, ps) for r in s.itertuples()]
    # gestão do Rudá (sem e com piramidação)
    dfi = adicionar_padrao(df)
    zz = zigzag(dfi, k=1.5)
    zz = zz[zz["tipo"] == "fundo"]
    fp = zz["preco"].to_numpy(dtype=float)
    cp = np.array([pos[d] for d in zz["confirmado_em"]], dtype=float)
    zf = zigzag(dfi, k=1.0)                       # zigue-zague mais fino para conduzir o stop
    zf = zf[zf["tipo"] == "fundo"]
    fp2 = zf["preco"].to_numpy(dtype=float)
    cp2 = np.array([pos[d] for d in zf["confirmado_em"]], dtype=float)
    g1 = ParamsGestao(custo_pct=ps.custo_pct)
    h1 = ParamsGestao2(custo_pct=ps.custo_pct)
    h2 = replace(h1, piramidar=True)
    ges = []
    for r in s.itertuples():
        ti = pos[r.date]
        antigo = gestao(dfi, ti, r.entrada, r.stop, r.topo, fp, cp, g1)
        # stop de pânico na estrutura: caixote = 50% da caixa; LTB = fundo mais alto
        panico = (r.fundo + 0.5 * (r.topo - r.fundo)) if setup == "caixote" else r.fundo
        panico = min(panico, r.entrada - 0.25 * dfi["atr14"].iat[ti - 1])
        a = gestao2(dfi, ti, r.entrada, panico, r.topo, fp2, cp2, h1, stop_tecnico=r.stop)
        b = gestao2(dfi, ti, r.entrada, panico, r.topo, fp2, cp2, h2, stop_tecnico=r.stop)
        ges.append({**a, **{"gp_" + k[2:]: v for k, v in b.items()}, "gi_r": antigo["g_r"], "gi_tipo": antigo["g_tipo"]})
    res_df = pd.DataFrame(res)
    res_df = res_df.drop(columns=[c for c in res_df.columns if c in s.columns])  # 'alvo' já vem no sinal (v5)
    out = pd.concat([s.reset_index(drop=True), res_df, pd.DataFrame(ges)], axis=1)
    out = out.loc[:, ~out.columns.duplicated()]
    # mercado a favor: S&P 500 acima da média de 200 e média de 50 subindo (no dia do sinal)
    out["mercado_favor"] = out["date"].map(MERCADO).astype(float)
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
    ap.add_argument("--setup", default="caixote", choices=["caixote", "ltb", "ruda", "lt", "figuras", "retangulo"])
    a = ap.parse_args()
    if a.juntar:
        partes = sorted(Path(a.juntar).rglob(f"_base_{a.setup}_parte_*.parquet")) or sorted(Path(a.juntar).rglob("_base_parte_*.parquet"))
        base = pd.concat([pd.read_parquet(f) for f in partes], ignore_index=True).sort_values("date")
        print(f"{len(partes)} partes juntadas")
        base.to_parquet(Path(a.dados) / f"_base_{a.setup}.parquet")
        relatorio(base, a.dados, a.setup)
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
        for i, out in enumerate(ex.map(processar, [(at, a.dados, a.desde, a.setup) for at in ativos], chunksize=4)):
            if not out.empty:
                partes.append(out)
            if i % 50 == 0:
                print(f"  {i}/{len(ativos)}")
    base = pd.concat(partes, ignore_index=True).sort_values("date")
    if a.parte is not None:
        base.to_parquet(Path(a.dados) / f"_base_{a.setup}_parte_{a.parte}.parquet")
        return
    base.to_parquet(Path(a.dados) / f"_base_{a.setup}.parquet")
    relatorio(base, a.dados, a.setup)


def relatorio(base: pd.DataFrame, raiz: str, setup: str = "caixote") -> None:
    if setup in ("figuras", "retangulo"):
        b = base.copy(); b["cofre"] = b["date"] >= "2025-01-01"
        linhas = []
        for (st, cl, cf), g in b.groupby(["setup", "classe_regra", "cofre"]):
            for col in ("r", "r_figura", "r_protege"):
                x = g[col].dropna()
                linhas.append({"setup": st, "classe": cl, "período": "cofre 25-26" if cf else "dev 07-24", "saída": col,
                               "trades": len(x), "acerto": (x > 0).mean() if len(x) else np.nan, "R": x.mean() if len(x) else np.nan})
        md = ["# Backtest dos demais setups do Rudá", "", f"{len(base)} sinais em {base['simbolo'].nunique()} ativos.", "",
              pd.DataFrame(linhas).to_markdown(index=False, floatfmt=".3f"), ""]
        (Path(raiz) / f"_backtest_{setup}.md").write_text("\n".join(md), encoding="utf-8")
        print("\n".join(md[:4]))
        return
    if setup == "lt":
        b = base[base["r"].notna()].copy()
        b["cofre"] = b["date"] >= "2025-01-01"
        linhas = []
        for (d, cl, cf), g in b.groupby(["direcao", "classe_regra", "cofre"]):
            for col in ("r", "r_protege", "r_ema5"):
                linhas.append({"direção": d, "classe": cl, "período": "cofre 25-26" if cf else "dev 07-24",
                               "saída": col, "trades": len(g), "acerto": (g[col] > 0).mean(), "R": g[col].mean()})
        md = ["# Backtest LT do Rudá v2 (LTB compra, LTA venda)", "",
              f"{len(base)} sinais em {base['simbolo'].nunique()} ativos, {base['date'].min().date()} → {base['date'].max().date()}.",
              "Entrada no fechamento; stop de pânico na estrutura; saídas: r = alvo no topo anterior, r_protege = protege no alvo e conduz pela EMA5, r_ema5 = 0x0 em 1R e EMA5.", "",
              pd.DataFrame(linhas).to_markdown(index=False, floatfmt=".3f"), ""]
        (Path(raiz) / "_backtest_lt.md").write_text("\n".join(md), encoding="utf-8")
        print("\n".join(md))
        return

    fechados = base[base["r"].notna() & (base["tipo_saida"] != "em_aberto")]
    md = [f"# Backtest do {dict(ltb='rompimento de LTB', ruda='caixa do Rudá v3 (replays)').get(setup, 'caixote')}", "",
          f"{len(base)} rompimentos em {base['simbolo'].nunique()} ativos, {base['date'].min().date()} → {base['date'].max().date()}.",
          "Entrada no fechamento do rompimento; saída por stop, alvo 100%, invalidação ou 60 candles. Custos incluídos.",
          "Aviso: universo = S&P 500 ATUAL (viés de sobrevivência; corrige com a Massive).", "",
          "## Por classe da regra do Rudá", "", resumo(base, "classe_regra").to_markdown(floatfmt=".2f"), "",
          "## Por tipo de saída", "", fechados.groupby("tipo_saida")["r"].agg(["count", "mean"]).to_markdown(floatfmt=".2f"), "",
          "## Por ano (trades A e B)", "",
          resumo(fechados[fechados["classe_regra"].isin(["A", "B"])].assign(ano=lambda d: d["date"].dt.year), "ano")
          .to_markdown(floatfmt=".2f"), ""]
    # ---- gestão do Rudá vs alvo fixo, e filtro de mercado ----
    if "g_r" in base:
        ok = base["g_r"].notna() & ~base["g_tipo"].isin(["em_aberto"])
        b2 = base[ok]
        linhas = []
        for (classe, merc), g in b2.groupby(["classe_regra", "mercado_favor"], dropna=False):
            nomes = ((("alvo fixo 100%", "r"), ("trailing pivô", "gi_r"), ("trailing EMA5 (replays)", "g_r"),
                      ("EMA5 + piramidação", "gp_r")) if setup == "ruda" else
                     (("alvo fixo 100%", "r"), ("gestão antiga (stop intraday)", "gi_r"),
                      ("gestão Rudá 2 camadas", "g_r"), ("2 camadas + piramidação", "gp_r")))
            for nome, col in nomes:
                linhas.append({"classe": classe, "mercado": {1.0: "a favor", 0.0: "contra"}.get(merc, "?"),
                               "saída": nome, "trades": len(g), "acerto": (g[col] > 0).mean(),
                               "expectativa_R": g[col].mean(), "mediana_R": g[col].median(),
                               "fator_lucro": g.loc[g[col] > 0, col].sum() / -g.loc[g[col] <= 0, col].sum()})
        tab = pd.DataFrame(linhas)
        md += ["## Gestão do Rudá × alvo fixo (com e sem filtro de mercado)", "",
               "Mercado a favor = S&P 500 acima da média de 200 e média de 50 subindo no dia do sinal.", "",
               tab[tab["classe"].isin(["A", "B"])].to_markdown(index=False, floatfmt=".3f"), "",
               "### Como os trades com gestão terminaram (A e B)", "",
               b2[b2["classe_regra"].isin(["A", "B"])].groupby("g_tipo")["g_r"].agg(["count", "mean"]).to_markdown(floatfmt=".2f"), ""]
    anos = max(1.0, (base["date"].max() - base["date"].min()).days / 365.25)
    md += ["## Monte Carlo (1 ano, 5.000 caminhos)", ""]
    linhas = []
    cenarios = [("A · alvo fixo", "A", "r", False, 0.02), ("B · alvo fixo", "B", "r", False, 0.01)]
    if "g_r" in fechados:
        cenarios += [("A · gestão Rudá", "A", "g_r", False, 0.02), ("A · gestão + pirâmide", "A", "gp_r", False, 0.02),
                     ("A · gestão + pirâmide · mercado a favor", "A", "gp_r", True, 0.02)]
    for nome, classe, col, filtro, risco in cenarios:
        sel = fechados["classe_regra"] == classe
        if filtro:
            sel &= fechados["mercado_favor"] == 1
        r = fechados.loc[sel, col].to_numpy()
        tpa = int(round(len(r) / anos))
        if tpa >= 1:
            mc = monte_carlo(r, risco, tpa)
            if mc:
                linhas.append({"cenário": nome, "expectativa_R": float(np.nanmean(r)), **mc})
    if linhas:
        md += [pd.DataFrame(linhas).to_markdown(index=False, floatfmt=".3f"), "",
               "Leitura: trades_por_ano conta TODOS os sinais do universo; na vida real você filtra e opera menos.", ""]
    texto = "\n".join(md)
    Path(raiz, "_backtest.md" if setup == "caixote" else f"_backtest_{setup}.md").write_text(texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(texto)
    print(texto)


if __name__ == "__main__":
    main()
