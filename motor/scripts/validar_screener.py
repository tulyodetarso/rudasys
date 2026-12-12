"""Validação do SCREENER DO RUDÁ (rudasys/screener_ruda.py) no universo inteiro, de 2007 até hoje.

    python scripts/validar_screener.py                      # varre tudo e gera o relatório
    python scripts/validar_screener.py --parte 0 --de 2     # só varre a parte 0 de 2 (em paralelo com a parte 1)
    python scripts/validar_screener.py --juntar --de 2      # junta as partes e gera o relatório
    python scripts/validar_screener.py --so-relatorio       # refaz só o relatório a partir da varredura gravada

Universo (item 1): ações do S&P 500 (universo/sp500.csv), ETFs de setor (XL*), ouro (XAUUSD), petróleo (WTI) e
S&P 500 (SPX, "um entre Nasdaq e S&P"). Não há Dow em dados/indice.

Cada sinal "entrar" é simulado SÓ com rudasys/validacao.py, com duas gestões:
  (a) "Rudá": validacao.simular_trade_ruda — pânico do item 43, tela do item 44 (fechamento), zero no 1:1 /
      1ª trava (50), EMA5 depois do movimento começar (51), sai antes do earnings (52). R = entrada − pânico.
  (b) "estrutura": validacao.simular_trade — stop no fundo da caixinha/estrutura, alvo = projeção de 100% da figura.
Carteira (validacao.simular_carteira): US$ 1.000; risco pela mão do item 47 (2% cheia, 1% meia); máx. 4 posições
e 10 entradas no mês (item 11); 1 por setor (item 10); só dinheiro (exposição 1,0) e alavancada (sem limite).

Saídas: dados/_varredura_screener.parquet (todas as avaliações), dados/_sinais_screener.parquet (os "entrar" com os
resultados das duas gestões) e dados/_validacao_screener.md (relatório).
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from rudasys.screener_ruda import (COMMODITIES_RUDA, ETFS_SETOR, INDICES_RUDA, NAO_DECIDEM,  # noqa: E402
                                   PAINEL, Contexto, varrer)
from rudasys.validacao import ic_por_mes, simular_carteira, simular_trade, simular_trade_ruda  # noqa: E402

DADOS = RAIZ / "dados"
DESDE = "2007-01-01"
COFRE = pd.Timestamp("2025-01-01")
PERIODOS = {"dev 2007–2024": (pd.Timestamp(DESDE), COFRE), "cofre 2025–2026": (COFRE, pd.Timestamp("2100-01-01"))}


def universo() -> pd.DataFrame:
    u = pd.read_csv(RAIZ / "universo" / "sp500.csv")
    linhas = [(r.simbolo, "acao", "acao", r.setor) for r in u.itertuples()]
    setor_do_etf = u.drop_duplicates("etf_setor").set_index("etf_setor")["setor"].to_dict()
    linhas += [(e, "etf", "acao", setor_do_etf.get(e, e)) for e in sorted(ETFS_SETOR)]
    linhas += [(s, "commodity", "commodity", "Commodity: " + nome) for s, nome in COMMODITIES_RUDA.items()]
    linhas += [(s, "indice", "indice", "Índice") for s in INDICES_RUDA]
    df = pd.DataFrame(linhas, columns=["simbolo", "classe", "pasta", "setor"])
    df["arquivo"] = [DADOS / p / f"{s}.parquet" for s, p in zip(df["simbolo"], df["pasta"])]
    return df[df["arquivo"].map(Path.exists)].reset_index(drop=True)


def contexto() -> Contexto:
    u = pd.read_csv(RAIZ / "universo" / "sp500.csv")
    etfs = {e: pd.read_parquet(DADOS / "acao" / f"{e}.parquet") for e in sorted(ETFS_SETOR)}
    return Contexto(spx=pd.read_parquet(DADOS / "indice" / "SPX.parquet"), etfs=etfs,
                    setor_etf=dict(zip(u["simbolo"], u["etf_setor"])), setor=dict(zip(u["simbolo"], u["setor"])),
                    earnings=pd.read_parquet(DADOS / "_earnings.parquet"),
                    universo=dict(zip(u["simbolo"], u["classe"])))


def _compactar(r: dict) -> dict:
    out = {k: r[k] for k in ("simbolo", "classe_ativo", "date", "t", "status", "entrada", "atr14", "stop_panico",
                             "stop_tela", "stop_estrutura", "alvo_1", "trava_1", "alvo_figura", "espaco_r", "mao",
                             "risco_pct")}
    out["figura"] = r["figura"]["tipo"]
    out["linha"] = r["figura"]["linha"]
    out["caixinha_fundo"] = r["figura"].get("caixinha", {}).get("fundo")
    out["figuras_vistas"] = " × ".join(r["figuras_vistas"])
    out["vetos"] = " | ".join(r["vetos"])
    for i in r["itens"]:
        out[f"i{i['n']}"] = np.nan if i["passou"] is None else float(i["passou"])
    return out


def varrer_parte(parte: int, de: int) -> pd.DataFrame:
    U = universo()
    ctx = contexto()
    linhas = []
    t0 = time.time()
    for k, a in enumerate(U.itertuples()):
        if k % de != parte:
            continue
        df = pd.read_parquet(a.arquivo)
        res = varrer(df, a.simbolo, a.classe, DESDE, ctx, so_candidatos=True, completo=True)
        if res.empty:
            continue
        earn = ctx.earnings_de(a.simbolo) if a.classe == "acao" else None
        intradia = a.classe not in ("acao", "etf")
        for r in res.to_dict("records"):
            x = _compactar(r)
            x["setor"] = a.setor
            x["intradia"] = intradia
            if r["status"] == "entrar":
                t = int(r["t"])
                s = simular_trade_ruda(df, t, r["entrada"], r["stop_panico"], r["stop_tela"], alvo_1=r["alvo_1"],
                                       earnings=earn, intradia=intradia)
                e = simular_trade(df, t, r["entrada"], r["stop_estrutura"], r["alvo_figura"])
                for pref, sd in (("ruda", s), ("estr", e)):
                    x[f"r_{pref}"] = sd.r if sd else np.nan
                    x[f"saida_{pref}"] = sd.data if sd else pd.NaT
                    x[f"tipo_{pref}"] = sd.tipo if sd else None
                    x[f"dias_{pref}"] = sd.dias if sd else np.nan
            linhas.append(x)
        print(f"[{parte}/{de}] {k + 1}/{len(U)} {a.simbolo}: {len(res)} avaliações "
              f"({(res['status'] == 'entrar').sum()} entrar)  {time.time() - t0:.0f}s", flush=True)
    return pd.DataFrame(linhas)


# ------------------------------------------------------------------------------------------------ relatório
def _fmt_ic(ic):
    return "—" if not np.all(np.isfinite(ic)) else f"[{ic[0]:+.2f}; {ic[1]:+.2f}]"


def _linha_stats(g: pd.DataFrame, col: str) -> str:
    g = g[g[col].notna()]
    if g.empty:
        return "0 | — | — | —"
    ic = ic_por_mes(g[col], g["date"])
    return f"{len(g)} | {100 * (g[col] > 0).mean():.0f}% | {g[col].mean():+.2f} | {_fmt_ic(ic)}"


def _tabela_stats(S: pd.DataFrame, por: str | None) -> list[str]:
    out = ["| Período | " + (f"{por} | " if por else "") + "Gestão | Sinais | Acerto | R médio | IC95 por mês |",
           "|---|" + ("---|" if por else "") + "---|---:|---:|---:|---|"]
    for nome, (a, b) in PERIODOS.items():
        P = S[(S["date"] >= a) & (S["date"] < b)]
        grupos = [(None, P)] if not por else sorted(P.groupby(por), key=lambda x: str(x[0]))
        for chave, g in grupos:
            for gest, col in (("Rudá", "r_ruda"), ("estrutura", "r_estr")):
                cel = _linha_stats(g, col).split(" | ")
                out.append(f"| {nome} | " + (f"{chave} | " if por else "") + f"{gest} | " + " | ".join(cel) + " |")
    return out


def _spx(a: pd.Timestamp, b: pd.Timestamp) -> tuple[float, float]:
    s = pd.read_parquet(DADOS / "indice" / "SPX.parquet")["close"].loc[a:b]
    if len(s) < 2:
        return float("nan"), float("nan")
    anos = max(1e-9, (s.index[-1] - s.index[0]).days / 365.25)
    return float((s.iloc[-1] / s.iloc[0]) ** (1 / anos) - 1), float((s / s.cummax() - 1).min())


def _carteiras(S: pd.DataFrame) -> list[str]:
    out = ["| Período | Gestão | Exposição | Trades | Trades/ano | Acerto | R médio | CAGR | Pior queda | "
           "Maior seq. de stops | Capital final | S&P comprado: CAGR | S&P: pior queda | Janela |",
           "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for nome, (a, b) in PERIODOS.items():
        for gest, pref in (("Rudá", "ruda"), ("estrutura", "estr")):
            stop_col = "stop_panico" if pref == "ruda" else "stop_estrutura"
            T = S[S[f"r_{pref}"].notna()].copy()
            T = T.rename(columns={f"r_{pref}": "r", f"saida_{pref}": "saida_data"})
            T["stop"] = T[stop_col]
            T["setup"] = T["figura"]
            T["prioridade"] = np.where(T["mao"] == "cheia", 0, 1)
            T = T.sort_values(["date", "prioridade", "simbolo"])[
                ["simbolo", "date", "saida_data", "r", "entrada", "stop", "setor", "setup", "risco_pct",
                 "prioridade", "intradia"]]
            for expo_nome, expo in (("só dinheiro (1,0)", 1.0), ("alavancada (sem limite)", None)):
                res = simular_carteira(T, capital=1000.0, max_pos=4, exposicao_max=expo, um_por_setor=True,
                                       inicio=str(a.date()), fim=str(b.date()), max_mes=10)
                if res.trades == 0:
                    out.append(f"| {nome} | {gest} | {expo_nome} | 0 | — | — | — | — | — | — | — | — | — | — |")
                    continue
                ini, fim = res.curva.index[0], res.curva.index[-1]
                anos = max(1e-9, (fim - ini).days / 365.25)
                sc, sq = _spx(ini, fim)
                out.append(f"| {nome} | {gest} | {expo_nome} | {res.trades} | {res.trades / anos:.1f} | "
                           f"{100 * res.acerto:.0f}% | {res.r_medio:+.2f} | {100 * res.cagr:+.1f}% | "
                           f"{100 * res.pior_queda:.1f}% | {res.maior_seq_stops} | {res.capital_final:,.0f} | "
                           f"{100 * sc:+.1f}% | {100 * sq:.1f}% | {ini.date()} a {fim.date()} |")
    return out


def _funil(V: pd.DataFrame) -> list[str]:
    decide = [n for n in range(1, 57) if n not in NAO_DECIDEM]
    cols = [f"i{n}" for n in decide if f"i{n}" in V]
    falhas = (V[cols] == 0)
    unico = falhas[falhas.sum(axis=1) == 1]
    out = [f"Rompimentos avaliados: {len(V)}; entrar: {(V['status'] == 'entrar').sum()}. São os candles com figura "
           "disparada que passaram no pré-filtro barato de `varrer` — candle cheio (item 30), preço ≥ $10 (2), "
           "scanner de OBV (5) e não esticado (33) — por isso esses quatro itens quase não aparecem abaixo: "
           "os candles que falham neles nem chegam a ser avaliados.", "",
           "| Item | Tipo | Falha (painel) | % dos rompimentos que falham | Veto ÚNICO (seria 'entrar' sem ele) |",
           "|---:|---|---|---:|---:|"]
    for n, c in zip(decide, cols):
        tipo, _, falha = PAINEL[n]
        pct = 100 * falhas[c].mean()
        if pct == 0 and unico[c].sum() == 0:
            continue
        falha = re.sub(r"\{\w+\}", "<…>", falha or "—")
        out.append(f"| {n} | {tipo} | {falha} | {pct:.1f}% | {int(unico[c].sum())} |")
    return out


def relatorio(V: pd.DataFrame) -> str:
    S = V[V["status"] == "entrar"].copy().sort_values(["date", "simbolo"]).reset_index(drop=True)
    L = ["# Validação do screener do Rudá", "",
         f"Gerado por `scripts/validar_screener.py` em {pd.Timestamp.now():%Y-%m-%d %H:%M}. Dados de {DESDE} a "
         f"{V['date'].max().date() if len(V) else '—'}. Regras: `docs/aulas/REGULAMENTO_RUDA.md`, seção 13 "
         "(código: `rudasys/screener_ruda.py`). Simulação só por `rudasys/validacao.py`.", "",
         "**Universo:** " + ", ".join(f"{k}: {v}" for k, v in V.groupby("classe_ativo")["simbolo"].nunique().items())
         + " ativos com ao menos um rompimento avaliado. Ações = composição ATUAL do S&P 500 (viés de "
           "sobrevivência: quem saiu do índice não está no teste).", "",
         "**Gestões:** (a) *Rudá* = pânico do item 43, tela do 44 no fechamento, zero no 1:1/1ª trava (50), "
         "EMA5 depois do 1:1 (51), sai antes do earnings (52); R = entrada − pânico. (b) *estrutura* = stop no fundo "
         "da caixinha/estrutura − 0,1 ATR, alvo = projeção de 100% da figura (`simular_trade`). R líquido de custo "
         "(0,05% por ponta), cortado em [−3; +10]. IC95 = bootstrap em blocos mensais (`ic_por_mes`; precisa de ≥ 8 "
         "meses com trade, senão '—').", ""]
    L += ["## Sinais 'entrar' e resultado por trade", ""] + _tabela_stats(S, None) + [""]
    L += ["### Por classe de ativo", ""] + _tabela_stats(S, "classe_ativo") + [""]
    L += ["### Por figura", ""] + _tabela_stats(S, "figura") + [""]
    L += ["### Mão (item 47)", ""] + _tabela_stats(S, "mao") + [""]
    if len(S):
        L += ["### Como saíram (gestão Rudá)", "", "| Saída | Trades | R médio |", "|---|---:|---:|"]
        for tipo, g in S.groupby("tipo_ruda"):
            L.append(f"| {tipo} | {len(g)} | {g['r_ruda'].mean():+.2f} |")
        L += ["", f"Trades no teto de +10R: Rudá {int((S['r_ruda'] >= 10).sum())}, estrutura "
                  f"{int((S['r_estr'] >= 10).sum())}.", ""]
    L += ["## Carteira com US$ 1.000", "",
          "Risco pela mão do item 47 (2% cheia / 1% meia) sobre o stop da gestão; máx. 4 posições e 10 entradas no "
          "mês (item 11); 1 por setor (item 10); no mesmo dia, mão cheia primeiro e depois ordem alfabética. "
          "Item 55 (5 stops seguidos, curva × EMA5, drawdown) NÃO aplicado. S&P comprado = SPX na mesma janela da "
          "curva da carteira (sem dividendos).", ""] + (_carteiras(S) if len(S) else ["Sem sinais."]) + [""]
    L += ["## Funil: o que vetou os rompimentos", ""] + _funil(V) + [""]
    L += ["## Itens que não decidem aqui", "",
          "- Carteira/conta: 10 e 11 viram regras da carteira (1 por setor; 4 posições; 10 entradas/mês); 55 não "
          "aplicado.",
          "- Alertas que nunca vetam: 12 (setor), 13 (mercado confuso), 45 (stop longe).",
          "- Qualidade/mão: 24–28 e 47–49. Mão cheia só com 28 ou 50 do 50 + 24 + 26 (item 47); a divergência "
          "IFR/MACD × OBV do item 48 não tem medida no regulamento e não foi mecanizada.",
          "- Condução simulada (gestão Rudá): 43, 44, 46, 50, 51, 52. Não simulados: 53 (sinais de exaustão para "
          "'apertar', discricionários) e 54 (piramidação: a carteira não soma posição).",
          "- 56 (saída de pullback) é lista paralela: só informação, não entra na validação.", ""]
    if len(S):
        L += ["## Lista dos sinais 'entrar'", "",
              "| Data | Ativo | Classe | Figura | Mão | Entrada | Pânico | Espaço | R Rudá (saída) | R estrutura (saída) |",
              "|---|---|---|---|---|---:|---:|---:|---:|---:|"]
        for r in S.itertuples():
            esp = "—" if pd.isna(r.espaco_r) else f"{r.espaco_r:.1f}R"
            L.append(f"| {r.date.date()} | {r.simbolo} | {r.classe_ativo} | {r.figura} | {r.mao} | {r.entrada:.2f} | "
                     f"{r.stop_panico:.2f} | {esp} | {r.r_ruda:+.2f} ({r.tipo_ruda}) | {r.r_estr:+.2f} ({r.tipo_estr}) |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parte", type=int)
    ap.add_argument("--de", type=int, default=1)
    ap.add_argument("--juntar", action="store_true")
    ap.add_argument("--so-relatorio", action="store_true")
    a = ap.parse_args()
    if a.so_relatorio:
        V = pd.read_parquet(DADOS / "_varredura_screener.parquet")
        (DADOS / "_validacao_screener.md").write_text(relatorio(V), encoding="utf-8")
        print("relatório refeito")
        return
    if a.parte is not None:
        V = varrer_parte(a.parte, a.de)
        V.to_parquet(DADOS / f"_varredura_parte{a.parte}de{a.de}.parquet")
        print("parte gravada:", len(V))
        return
    if a.juntar:
        V = pd.concat([pd.read_parquet(DADOS / f"_varredura_parte{i}de{a.de}.parquet") for i in range(a.de)],
                      ignore_index=True)
    else:
        V = varrer_parte(0, 1)
    V = V.sort_values(["date", "simbolo"]).reset_index(drop=True)
    assert not V.duplicated(["simbolo", "date"]).any(), "avaliação duplicada"
    V.to_parquet(DADOS / "_varredura_screener.parquet")
    S = V[V["status"] == "entrar"].reset_index(drop=True)
    S.to_parquet(DADOS / "_sinais_screener.parquet")
    (DADOS / "_validacao_screener.md").write_text(relatorio(V), encoding="utf-8")
    if a.juntar:
        for i in range(a.de):
            (DADOS / f"_varredura_parte{i}de{a.de}.parquet").unlink()
    print(f"{len(V)} avaliações, {len(S)} sinais 'entrar' -> dados/_validacao_screener.md")


if __name__ == "__main__":
    main()
