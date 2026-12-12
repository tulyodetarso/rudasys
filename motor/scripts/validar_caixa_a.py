"""Revalida a CAIXA A de produção (caixa_ruda v5) só com o motor oficial (rudasys/validacao.py).

Entrada: dados/_base_ruda.parquet gerado pelo backtest do Actions com o código de produção
(scripts/backtest_caixote.py --setup ruda). Daqui só se usam os SINAIS (ativo, data, entrada, stop, topo,
fundo, classe); cada trade é simulado de novo a partir dos preços por validacao.simular_trade.

Regras de produção reproduzidas:
  - só classe A, só ações (rodada_diaria rebaixa os outros mercados para B)
  - entrada no fechamento do rompimento; stop de pânico na estrutura (o 'stop' do sinal); alvo = 100% da
    altura da caixa a partir do topo; sem 0x0, sem trailing; até 250 pregões
  - risco 2% por trade; até 5 posições; 1 por setor

    python scripts/validar_caixa_a.py
Saída: dados/_validacao_caixa_a.md e dados/_trades_caixa_a.parquet
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rudasys.validacao import ic_por_mes, simular_carteira, simular_trade  # noqa: E402

DADOS = Path("dados")
CUSTO = 0.0005
FIM_DEV = pd.Timestamp("2025-01-01")


def carregar_sinais() -> pd.DataFrame:
    b = pd.read_parquet(DADOS / "_base_ruda.parquet")
    b["date"] = pd.to_datetime(b["date"])
    b = b[(b["classe_regra"] == "A") & (b["classe_ativo"] == "acao")].copy()
    # um sinal por ativo e dia (rompimento antes de pullback), como na publicação
    ordem = {"rompimento": 0, "caixinha+LTB": 1, "pullback": 2}
    b["_o"] = b["entrada_tipo"].map(ordem).fillna(9)
    b = b.sort_values(["simbolo", "date", "_o"]).drop_duplicates(["simbolo", "date"]).drop(columns="_o")
    return b.reset_index(drop=True)


def simular(b: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for sym, g in b.groupby("simbolo"):
        df = pd.read_parquet(DADOS / "acao" / f"{sym}.parquet")
        df = df[df.index.notna()].sort_index()
        pos = {d: i for i, d in enumerate(df.index)}
        for r in g.itertuples():
            t = pos.get(r.date)
            if t is None:
                continue
            alvo = float(r.alvo) if pd.notna(getattr(r, "alvo", np.nan)) else float(r.topo + (r.topo - r.fundo))  # alvo do painel
            s = simular_trade(df, t, float(r.entrada), float(r.stop), alvo, horizonte=250, custo=CUSTO)
            if s is None:
                continue
            linhas.append({"simbolo": sym, "date": r.date, "entrada": float(r.entrada), "stop": float(r.stop),
                           "alvo": alvo, "saida_data": s.data, "saida_preco": s.preco, "r": s.r, "tipo": s.tipo,
                           "dias": s.dias, "vol_x": getattr(r, "f_vol_x", np.nan)})
    return pd.DataFrame(linhas)


def main() -> None:
    b = carregar_sinais()
    T = simular(b)
    u = pd.read_csv("universo/sp500.csv")
    T["setor"] = T["simbolo"].map(dict(zip(u["simbolo"], u["setor"])))
    T.to_parquet(DADOS / "_trades_caixa_a.parquet")
    dev, cofre = T[T["date"] < FIM_DEV], T[T["date"] >= FIM_DEV]
    md = ["# Revalidação da caixa A de produção (motor oficial)", "",
          "Sinais: código de produção (caixa_ruda v5) rodado no Actions. Trades: validacao.simular_trade.",
          "Atenção: 2025–2026 NÃO é cofre limpo para esta regra (foi olhado ao desenhá-la em 11–12/12).", ""]
    md.append("## Por trade")
    md.append("| Período | Trades | Acerto | R médio | IC95 por mês | Mediana |")
    md.append("|---|---:|---:|---:|---|---:|")
    for nome, p in (("2007–2024", dev), ("2025–2026", cofre)):
        lo, hi = ic_por_mes(p["r"], p["date"]) if len(p) else (np.nan, np.nan)
        md.append(f"| {nome} | {len(p)} | {(p['r'] > 0).mean():.0%} | {p['r'].mean():+.3f} | [{lo:+.2f}; {hi:+.2f}] | {p['r'].median():+.2f} |")
    # conta de US$ 1.000: cada ano começando do zero
    spx = pd.read_parquet(DADOS / "indice" / "SPX.parquet")["close"].dropna()
    md += ["", "## Conta de US$ 1.000 começando em 1º de janeiro de cada ano (sinais daquele ano)", "",
           "| Ano | Só dinheiro: saldo | pior queda | trades | acerto | Alavancada: saldo | pior queda | S&P 500 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    anos = []
    for ano in range(2008, 2027):
        p = T[T["date"].dt.year == ano]
        s = spx[(spx.index.year == ano)]
        sp = 1000 * s.iloc[-1] / s.iloc[0] if len(s) > 1 else np.nan
        if p.empty:
            md.append(f"| {ano} | 1000 | 0% | 0 | — | 1000 | 0% | {sp:.0f} |")
            anos.append((ano, 1000, 1000, sp, 0.0))
            continue
        c = simular_carteira(p, capital=1000, risco=0.02, max_pos=5, exposicao_max=1.0)
        a = simular_carteira(p, capital=1000, risco=0.02, max_pos=5, exposicao_max=None)
        md.append(f"| {ano} | {c.capital_final:.0f} | {c.pior_queda:.0%} | {c.trades} | {c.acerto:.0%} | "
                  f"{a.capital_final:.0f} | {a.pior_queda:.0%} | {sp:.0f} |")
        anos.append((ano, c.capital_final, a.capital_final, sp, c.pior_queda))
    A = pd.DataFrame(anos, columns=["ano", "dinheiro", "alavancada", "spx", "queda"])
    md += ["", f"Mediana dos anos — só dinheiro: US$ {A['dinheiro'].median():.0f}; alavancada: US$ {A['alavancada'].median():.0f}; "
               f"S&P: US$ {A['spx'].median():.0f}. Anos no prejuízo (só dinheiro): {(A['dinheiro'] < 1000).sum()} de {len(A)}."]
    # contínuo 2008→fim
    for rot, ex in (("só dinheiro", 1.0), ("alavancada", None)):
        c = simular_carteira(T[T["date"] >= "2008-01-01"], capital=1000, risco=0.02, max_pos=5, exposicao_max=ex)
        md.append(f"Contínuo 2008→2026 ({rot}): US$ {c.capital_final:.0f}, {c.cagr:+.1%} ao ano, pior queda {c.pior_queda:.0%}, "
                  f"{c.trades} trades, acerto {c.acerto:.0%}, maior sequência de stops {c.maior_seq_stops}.")
    s = spx[spx.index >= "2008-01-01"]
    md.append(f"S&P 500 comprado 2008→2026: US$ {1000 * s.iloc[-1] / s.iloc[0]:.0f}, pior queda {(s / s.cummax() - 1).min():.0%} (só preço).")
    (DADOS / "_validacao_caixa_a.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
