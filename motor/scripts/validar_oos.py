"""Teste FORA DA AMOSTRA da caixa A — segue o pré-registro docs/diagnostico/pre_registro_oos_2026-12-15.md.

Usa só o motor oficial (rudasys/validacao.py). Nada aqui escolhe parâmetro: tudo foi fixado no pré-registro.

    python scripts/validar_oos.py --base dados/_base_oos.parquet --universo universo/oos_acoes.csv \
        --classes acao --saida dados/_validacao_oos_acoes.md --liquidez 5e6
    python scripts/validar_oos.py --base dados/_base_oos_fut.parquet --universo universo/oos_futuros.csv \
        --classes commodity indice --saida dados/_validacao_oos_futuros.md
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rudasys.validacao import ic_por_mes, simular_carteira, simular_trade  # noqa: E402

CUSTO = {"acao": 0.0005, "commodity": 0.0003, "indice": 0.0002}
ORDEM = {"rompimento": 0, "caixinha+LTB": 1, "pullback": 2}
SEED = 20261215
SORTEIOS = 20  # dias sorteados por trade para a base do acaso


def precos(dados: Path, classe: str, sym: str) -> pd.DataFrame:
    df = pd.read_parquet(dados / classe / f"{sym}.parquet")
    return df[df.index.notna()].sort_index()


def sinais(base: Path, classes: list[str]) -> pd.DataFrame:
    b = pd.read_parquet(base)
    b["date"] = pd.to_datetime(b["date"])
    b = b[(b["classe_regra"] == "A") & (b["classe_ativo"].isin(classes))].copy()
    b["_o"] = b["entrada_tipo"].map(ORDEM).fillna(9)
    b = b.sort_values(["simbolo", "date", "_o"]).drop_duplicates(["simbolo", "date"]).drop(columns="_o")
    return b.reset_index(drop=True)


def simular(b: pd.DataFrame, dados: Path, liquidez: float | None, rng: np.random.Generator):
    linhas, aleat, fora_liq = [], [], 0
    for (sym, classe), g in b.groupby(["simbolo", "classe_ativo"]):
        df = precos(dados, classe, sym)
        pos = {d: i for i, d in enumerate(df.index)}
        dv = (df["close"] * df["volume"]).rolling(50).median()
        for r in g.itertuples():
            t = pos.get(r.date)
            if t is None:
                continue
            if liquidez and classe == "acao" and not (dv.iat[t - 1] >= liquidez):
                fora_liq += 1
                continue
            alvo = float(r.alvo) if pd.notna(getattr(r, "alvo", np.nan)) else float(r.topo + (r.topo - r.fundo))
            s = simular_trade(df, t, float(r.entrada), float(r.stop), alvo, horizonte=250, custo=CUSTO[classe])
            if s is None:
                continue
            linhas.append({"simbolo": sym, "classe": classe, "date": r.date, "entrada": float(r.entrada),
                           "stop": float(r.stop), "alvo": alvo, "saida_data": s.data, "r": s.r, "tipo": s.tipo,
                           "dias": s.dias})
            # base de comparação: mesma ação, dia sorteado, mesmo stop e alvo em % do preço
            cand = np.arange(250, len(df) - 2)
            for u in (rng.choice(cand, size=SORTEIOS) if len(cand) else []):
                e = float(df["close"].iat[int(u)])
                sa = simular_trade(df, int(u), e, e * r.stop / r.entrada, e * alvo / r.entrada, horizonte=250,
                                   custo=CUSTO[classe])
                if sa is not None:
                    aleat.append(sa.r)
    return pd.DataFrame(linhas), np.array(aleat), fora_liq


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--universo", required=True)
    ap.add_argument("--classes", nargs="+", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--liquidez", type=float, default=None)
    a = ap.parse_args()
    rng = np.random.default_rng(SEED)
    b = sinais(Path(a.base), a.classes)
    T, A, fora_liq = simular(b, Path(a.dados), a.liquidez, rng)
    ruins = int((~np.isfinite(T["r"])).sum()) if len(T) else 0
    if ruins:  # emenda 1 do pré-registro: preço faltando no caminho do trade -> trade descartado e contado
        print("trades sem preço válido:", T.loc[~np.isfinite(T["r"]), ["simbolo", "date"]].to_string())
        T = T[np.isfinite(T["r"])].reset_index(drop=True)
    A = A[np.isfinite(A)]
    u = pd.read_csv(a.universo)
    setor = dict(zip(u["simbolo"], u["setor"])) if "setor" in u else {}
    T["setor"] = T["simbolo"].map(setor).fillna(T["simbolo"])
    T.to_parquet(Path(a.saida).with_suffix(".parquet"))
    md = [f"# Teste fora da amostra — {', '.join(a.classes)}", "",
          f"Base: {a.base}. Sinais A: {len(b)}; fora pelo filtro de liquidez: {fora_liq}; trades simulados: {len(T)}; descartados por preço faltando: {ruins}.", ""]
    if T.empty:
        Path(a.saida).write_text("\n".join(md + ["Nenhum trade."]), encoding="utf-8")
        print("\n".join(md)); return
    r = T["r"]
    lo, hi = ic_por_mes(r, T["date"])
    top5 = r.sort_values(ascending=False).iloc[5:].mean() if len(r) > 5 else np.nan
    md += ["## Por trade", "",
           f"- Trades {len(T)} · acerto {(r > 0).mean():.0%} · R médio {r.mean():+.3f} · IC95 por mês [{lo:+.2f}; {hi:+.2f}] · mediana {r.median():+.2f}",
           f"- Sem os 5 maiores: {top5:+.3f}",
           f"- Entradas ao acaso (mesmas ações, mesmo stop/alvo em %): R médio {A.mean():+.3f} (n={len(A)}) → excesso {r.mean() - A.mean():+.3f}",
           "", "| Período | Trades | R médio |", "|---|---:|---:|"]
    for nome, (i, f) in {"2007–2012": (2007, 2012), "2013–2018": (2013, 2018), "2019–2026": (2019, 2026)}.items():
        p = T[(T["date"].dt.year >= i) & (T["date"].dt.year <= f)]
        md.append(f"| {nome} | {len(p)} | {p['r'].mean():+.3f} |" if len(p) else f"| {nome} | 0 | — |")
    md += ["", "## Conta de US$ 1.000 (risco 2%, até 5 posições, 1 por setor)", "",
           "| Ano | Só dinheiro | Alavancada | Trades | Acerto |", "|---|---:|---:|---:|---:|"]
    for ano in range(2008, 2027):
        p = T[T["date"].dt.year == ano]
        if p.empty:
            md.append(f"| {ano} | 1000 | 1000 | 0 | — |"); continue
        c = simular_carteira(p, capital=1000, risco=0.02, max_pos=5, exposicao_max=1.0)
        al = simular_carteira(p, capital=1000, risco=0.02, max_pos=5, exposicao_max=None)
        md.append(f"| {ano} | {c.capital_final:.0f} | {al.capital_final:.0f} | {c.trades} | {c.acerto:.0%} |")
    for rot, ex in (("só dinheiro", 1.0), ("alavancada", None)):
        c = simular_carteira(T[T["date"] >= "2008-01-01"], capital=1000, risco=0.02, max_pos=5, exposicao_max=ex)
        md.append(f"\nContínuo 2008→2026 ({rot}): US$ {c.capital_final:.0f}, {c.cagr:+.1%} ao ano, pior queda "
                  f"{c.pior_queda:.0%}, {c.trades} trades.")
    # critério do pré-registro (só para o universo principal de ações)
    if a.classes == ["acao"]:
        ok = {"R médio ≥ +0,20": r.mean() >= 0.20, "IC95 acima de zero": lo > 0,
              "sem os 5 maiores > 0": top5 > 0, "excesso sobre o acaso ≥ +0,15": r.mean() - A.mean() >= 0.15}
        md += ["", "## Critério pré-registrado", ""] + [f"- {k}: {'PASSOU' if v else 'NÃO PASSOU'}" for k, v in ok.items()]
        md.append(f"\n**Veredito: {'APROVADA' if all(ok.values()) else 'REPROVADA'}** (precisa passar nos 4).")
    Path(a.saida).write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
