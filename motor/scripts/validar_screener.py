"""Validação do SCREENER DO RUDÁ (rudasys/screener_ruda.py) no universo, por PERÍODO (pré-registro de 12/12/2026).

    python scripts/validar_screener.py --periodo dev                    # 2007–2024 (desenvolvimento)
    python scripts/validar_screener.py --periodo dev --parte 0 --de 2   # só a parte 0 de 2 (em paralelo)
    python scripts/validar_screener.py --periodo dev --juntar --de 2    # junta as partes e gera o relatório
    python scripts/validar_screener.py --periodo dev --so-relatorio     # refaz só o relatório
    python scripts/validar_screener.py --periodo cofre                  # 2025 até o fim dos dados: rodar UMA vez,
                                                                        # com o código congelado

Período dev: os dados são CORTADOS antes de 2025-01-01 (nem o screener nem a simulação dos trades veem o cofre; um
trade aberto no fim de 2024 sai no último fechamento de 2024, 'tempo'). Período cofre: sinais de 2025-01-01 em
diante, com o histórico anterior só para indicadores e figuras.

Universo (item 1): ações do S&P 500 (universo/sp500.csv), ETFs de setor (XL*), ouro (XAUUSD), petróleo (WTI) e
S&P 500 (SPX, "um entre Nasdaq e S&P"). Não há Dow em dados/indice.

Cada sinal "entrar" é simulado SÓ com rudasys/validacao.py, com duas gestões:
  (a) "Rudá": validacao.simular_trade_ruda — pânico do item 43, tela do item 44 (fechamento), zero no 1:1 /
      1ª trava (50), EMA5 depois do movimento começar (51), sai antes do earnings (52). R = entrada − pânico.
  (b) "estrutura": validacao.simular_trade — stop no fundo da caixinha/estrutura, alvo = projeção de 100% da figura.
Carteira (validacao.simular_carteira): US$ 1.000; risco pela mão do item 47 (2% cheia, 1% meia); máx. 4 posições
e 10 entradas no mês (item 11); 1 por setor (item 10); só dinheiro (exposição 1,0) e alavancada (sem limite).

Saídas (P = dev ou cofre): dados/_varredura_screener_P.parquet (todas as avaliações), dados/_sinais_screener_P.parquet
(os "entrar" com os resultados das duas gestões) e dados/_validacao_screener_P.md (relatório).
Preço da época (B1): dados/_splits.parquet (scripts/baixar_splits.py); sem ele o item 2 fica None e o relatório avisa.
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
FIM_DADOS = pd.Timestamp("2100-01-01")
PERIODOS_TODOS = {"dev": ("dev 2007–2024", pd.Timestamp(DESDE), COFRE),
                  "cofre": ("cofre 2025–fim", COFRE, FIM_DADOS)}
PERIODO = "dev"                       # definido em main()
PERIODOS = {}                         # {nome: (início, fim)} do período em uso


def _usar_periodo(nome: str) -> None:
    global PERIODO, PERIODOS
    PERIODO = nome
    rot, a, b = PERIODOS_TODOS[nome]
    PERIODOS = {rot: (a, b)}


def _corte() -> pd.Timestamp:
    """Último instante de dados visível: dev corta antes do cofre; cofre usa tudo."""
    return PERIODOS_TODOS[PERIODO][2]


def _ler(arq: Path) -> pd.DataFrame:
    df = pd.read_parquet(arq)
    return df[df.index < _corte()]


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
    etfs = {e: _ler(DADOS / "acao" / f"{e}.parquet") for e in sorted(ETFS_SETOR)}
    arq_sp = DADOS / "_splits.parquet"
    return Contexto(spx=_ler(DADOS / "indice" / "SPX.parquet"), etfs=etfs,
                    setor_etf=dict(zip(u["simbolo"], u["etf_setor"])), setor=dict(zip(u["simbolo"], u["setor"])),
                    earnings=pd.read_parquet(DADOS / "_earnings.parquet"),
                    universo=dict(zip(u["simbolo"], u["classe"])),
                    splits=pd.read_parquet(arq_sp) if arq_sp.exists() else None)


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
        out[f"v{i['n']}"] = float(bool(i["decide"]) and i["passou"] is False)     # B4: veto de verdade
    return out


def varrer_parte(parte: int, de: int) -> pd.DataFrame:
    U = universo()
    ctx = contexto()
    linhas = []
    t0 = time.time()
    for k, a in enumerate(U.itertuples()):
        if k % de != parte:
            continue
        df = _ler(a.arquivo)
        res = varrer(df, a.simbolo, a.classe, PERIODOS_TODOS[PERIODO][1], ctx, so_candidatos=True, completo=True)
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
    s = _ler(DADOS / "indice" / "SPX.parquet")["close"].loc[a:b]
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
    """B4: conta como veto só o que DECIDE (coluna v{n} = decide e falhou), não `passou` — p.ex. o 'triângulo cedo'
    do item 22 é meia mão (decide=False) e não entra aqui."""
    decide = [n for n in range(1, 57) if n not in NAO_DECIDEM and f"v{n}" in V]
    cols = [f"v{n}" for n in decide]
    falhas = (V[cols] == 1)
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


def _frequencia(S: pd.DataFrame) -> tuple[list[str], float]:
    """Sinais 'entrar' por mês-calendário (todos os meses do período, inclusive os sem sinal) e o critério de
    frequência do pré-registro: entre ~2 e 10 por mês em média (A06 1:45:24)."""
    (rot, (a, b)), = PERIODOS.items()
    fim = min(b - pd.Timedelta(days=1), pd.Timestamp(_ultimo_dia_dados()))
    meses = pd.period_range(a, fim, freq="M")
    cont = S.groupby(S["date"].dt.to_period("M")).size().reindex(meses, fill_value=0)
    media = float(cont.mean()) if len(cont) else float("nan")
    passa = 2.0 <= media <= 10.0
    L = [f"Meses no período: {len(meses)} ({meses[0]} a {meses[-1]}). Sinais 'entrar': {len(S)}.", "",
         "| Média por mês | Mediana | Mín. | Máx. | Meses sem sinal | Meses com > 10 |",
         "|---:|---:|---:|---:|---:|---:|",
         f"| {media:.2f} | {cont.median():.0f} | {cont.min()} | {cont.max()} | {int((cont == 0).sum())} | "
         f"{int((cont > 10).sum())} |", "",
         f"**Critério de frequência do pré-registro (2 a 10 sinais 'entrar' por mês, em média): "
         f"{'PASSA' if passa else 'NÃO PASSA'}** (média {media:.2f}). Nenhum limite foi mexido por causa disto.", "",
         "Por ano (sinais 'entrar' e média por mês):", "", "| Ano | Sinais | Por mês |", "|---|---:|---:|"]
    for ano, g in cont.groupby(cont.index.year):
        L.append(f"| {ano} | {int(g.sum())} | {g.mean():.2f} |")
    return L, media


def _ultimo_dia_dados() -> pd.Timestamp:
    return _ler(DADOS / "indice" / "SPX.parquet").index.max()


def relatorio(V: pd.DataFrame, info_splits: str = "") -> str:
    S = V[V["status"] == "entrar"].copy().sort_values(["date", "simbolo"]).reset_index(drop=True)
    (rot, (a_, b_)), = PERIODOS.items()
    L = [f"# Validação do screener do Rudá — {rot}", "",
         f"Gerado por `scripts/validar_screener.py --periodo {PERIODO}` em {pd.Timestamp.now():%Y-%m-%d %H:%M}. "
         f"Sinais de {a_.date()} a {V['date'].max().date() if len(V) else '—'}"
         + (" (dados cortados antes de 2025-01-01: o cofre não é visto)" if PERIODO == "dev" else "")
         + ". Regras: `docs/aulas/REGULAMENTO_RUDA.md`, seção 13, com as correções e medidas [I] do pré-registro "
         "`docs/diagnostico/pre_registro_calibracao_2026-12-12.md` (código: `rudasys/screener_ruda.py`). "
         "Simulação só por `rudasys/validacao.py`.", "", info_splits, "",
         "**Universo:** " + ", ".join(f"{k}: {v}" for k, v in V.groupby("classe_ativo")["simbolo"].nunique().items())
         + " ativos com ao menos um rompimento avaliado. Ações = composição ATUAL do S&P 500 (viés de "
           "sobrevivência: quem saiu do índice não está no teste).", "",
         "**Gestões:** (a) *Rudá* = pânico do item 43, tela do 44 no fechamento, zero no 1:1/1ª trava (50), "
         "EMA5 depois do 1:1 (51), sai antes do earnings (52); R = entrada − pânico. (b) *estrutura* = stop no fundo "
         "da caixinha/estrutura − 0,1 ATR, alvo = projeção de 100% da figura (`simular_trade`). R líquido de custo "
         "(0,05% por ponta), cortado em [−3; +10]. IC95 = bootstrap em blocos mensais (`ic_por_mes`; precisa de ≥ 8 "
         "meses com trade, senão '—').", ""]
    freq, _ = _frequencia(S)
    L += ["## Frequência: sinais 'entrar' por mês", ""] + freq + [""]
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


def _info_splits() -> str:
    arq = DADOS / "_splits.parquet"
    if not arq.exists():
        return ("**Preço da época (B1): SEM tabela de splits** (`dados/_splits.parquet` ausente). O item 2 ficou None "
                "(não veta) e o número redondo do item 37 não entrou.")
    sp = pd.read_parquet(arq)
    return (f"**Preço da época (B1):** tabela de splits `dados/_splits.parquet` com {len(sp)} splits de "
            f"{sp['simbolo'].nunique()} ativos (Yahoo). Itens 2 e 37 (número redondo) sobre o preço da época.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--periodo", choices=sorted(PERIODOS_TODOS), required=True)
    ap.add_argument("--parte", type=int)
    ap.add_argument("--de", type=int, default=1)
    ap.add_argument("--juntar", action="store_true")
    ap.add_argument("--so-relatorio", action="store_true")
    a = ap.parse_args()
    _usar_periodo(a.periodo)
    P = a.periodo
    arq_v, arq_s, arq_md = (DADOS / f"_varredura_screener_{P}.parquet", DADOS / f"_sinais_screener_{P}.parquet",
                            DADOS / f"_validacao_screener_{P}.md")
    if a.so_relatorio:
        V = pd.read_parquet(arq_v)
        arq_md.write_text(relatorio(V, _info_splits()), encoding="utf-8")
        print("relatório refeito")
        return
    if a.parte is not None:
        V = varrer_parte(a.parte, a.de)
        V.to_parquet(DADOS / f"_varredura_{P}_parte{a.parte}de{a.de}.parquet")
        print("parte gravada:", len(V))
        return
    if a.juntar:
        V = pd.concat([pd.read_parquet(DADOS / f"_varredura_{P}_parte{i}de{a.de}.parquet") for i in range(a.de)],
                      ignore_index=True)
    else:
        V = varrer_parte(0, 1)
    V = V.sort_values(["date", "simbolo"]).reset_index(drop=True)
    assert not V.duplicated(["simbolo", "date"]).any(), "avaliação duplicada"
    a0, b0 = PERIODOS_TODOS[P][1], PERIODOS_TODOS[P][2]
    assert V["date"].between(a0, b0, inclusive="left").all(), "avaliação fora do período"
    V.to_parquet(arq_v)
    S = V[V["status"] == "entrar"].reset_index(drop=True)
    S.to_parquet(arq_s)
    arq_md.write_text(relatorio(V, _info_splits()), encoding="utf-8")
    if a.juntar:
        for i in range(a.de):
            (DADOS / f"_varredura_{P}_parte{i}de{a.de}.parquet").unlink()
    print(f"{len(V)} avaliações, {len(S)} sinais 'entrar' -> {arq_md.name}")


if __name__ == "__main__":
    main()
