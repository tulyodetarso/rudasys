"""Núcleo comum dos setups do Rudá (12/12/2026).

O backtest da caixa (v4) e da LT (v2) mostrou que o resultado é decidido pelas mesmas regras do Rudá,
qualquer que seja a figura:
  - entrada no FECHAMENTO do rompimento (A08 1:20, A22 0:50)
  - stop de pânico na ESTRUTURA (último fundo da figura); com gap, abaixo do gap se for mais baixo (A22 4:39, A05 3:55)
  - stop com espacinho: < 0,5 ATR é violinada (outliers de 122R no teste da LT); > 12% não entra (A18 1:36, A08)
  - espaço gráfico até o topo anterior / próxima trava (A23 39:55, A06 35:30, A08 4:23, A16 0:26)
  - vetos: esticado, 5+ candles seguidos, sem média no candle, afastado da EMA20, earnings (A11, A12, A15, A22)
Cada detector de figura entrega só: o candle do rompimento, o fundo de estrutura e o que é dele (tipo, nota).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..primitives.pivots import zigzag


@dataclass(frozen=True)
class ParamsComum:
    k_obstaculo_atr: float = 2.0
    stop_max_pct: float = 0.12
    risco_min_atr: float = 0.5
    esticado_atr: float = 1.5
    candles_seguidos_max: int = 5
    dist_ema20_max: float = 0.12
    espaco_min: float = 2.0
    earnings_dias: int = 7


class Contexto:
    """Indicadores e topos de obstáculo calculados uma vez por ativo."""

    def __init__(self, df: pd.DataFrame, p: ParamsComum = ParamsComum()):
        self.df, self.p = df, p
        pos = {d: i for i, d in enumerate(df.index)}
        ob = zigzag(df, k=p.k_obstaculo_atr)
        ob = ob[ob["tipo"] == "topo"]
        self.o_i = np.array([pos[d] for d in ob["date"]])
        self.o_c = np.array([pos[d] for d in ob["confirmado_em"]])
        self.o_p = ob["preco"].to_numpy(float)
        self.o, self.h, self.l, self.c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
        self.v = df["volume"].to_numpy()
        self.atr = df["atr14"].to_numpy()
        self.e5, self.e10, self.e20 = df["ema5"].to_numpy(), df["ema10"].to_numpy(), df["ema20"].to_numpy()
        self.m50, self.m200 = df["sma50"].to_numpy(), df["sma200"].to_numpy()
        self.obv = df["obv"].to_numpy()

    def obstaculo(self, t: int, entrada: float):
        ov = (self.o_c < t) & (self.o_i >= t - 500)
        acima = self.o_p[ov][self.o_p[ov] > entrada * 1.001]
        return float(acima.min()) if acima.size else None


def montar_sinal(cx: Contexto, t: int, setup: str, fundo_estrutura: float, nivel: float,
                 earnings=None, extra: dict | None = None, recusas_figura: list | None = None,
                 obs_figura: list | None = None, alvo_figura: float | None = None,
                 projecao_sem_obstaculo: bool = False) -> dict:
    """Aplica as regras comuns do Rudá ao rompimento no candle t (compra, entrada no fechamento)."""
    p = cx.p
    o, h, l, c = cx.o, cx.h, cx.l, cx.c
    a14 = cx.atr[t - 1]
    entrada = float(c[t])
    recusas, obs = list(recusas_figura or []), list(obs_figura or [])
    base = float(fundo_estrutura)
    if o[t] > h[t - 1]:
        base = min(base, float(h[t - 1]))
        obs.append("rompeu com gap")
    stop = float(base - 0.1 * a14)
    risco = entrada - stop
    if not risco > 0:
        recusas.append("stop acima da entrada")
        risco = np.nan
    elif risco < p.risco_min_atr * a14:
        recusas.append("stop curto demais (<0,5 ATR): violinada")
    elif risco / entrada > p.stop_max_pct:
        recusas.append("stop longe demais (%.0f%%)" % (100 * risco / entrada))
    rompe_atr = (entrada - nivel) / a14
    if rompe_atr > p.esticado_atr:
        recusas.append("rompimento esticado (%.1f ATR)" % rompe_atr)
    seg = 0
    for k in range(t, max(0, t - 10), -1):
        if c[k] > c[k - 1]:
            seg += 1
        else:
            break
    if seg >= p.candles_seguidos_max:
        recusas.append("%d candles seguidos de alta" % seg)
    if np.isfinite(cx.e20[t]) and entrada / cx.e20[t] - 1 > p.dist_ema20_max:
        recusas.append("afastado da EMA20")
    if not (l[t] <= 1.01 * max(cx.e5[t], cx.e10[t], cx.e20[t])):
        recusas.append("sem média no candle")
    earn = False
    if earnings is not None and len(earnings):
        d0 = cx.df.index[t]
        earn = bool(((earnings > d0) & (earnings <= d0 + pd.Timedelta(days=p.earnings_dias))).any())
        if earn:
            recusas.append("earnings em até %d dias" % p.earnings_dias)
    obst = cx.obstaculo(t, entrada)
    if obst is None and projecao_sem_obstaculo and alvo_figura and alvo_figura > entrada:
        obst = float(alvo_figura)                 # topo histórico: espaço medido pela projeção da figura
        obs.append("topo histórico: espaço pela projeção da figura")
    espaco = (obst - entrada) / risco if (obst and np.isfinite(risco)) else None
    if obst is None:
        recusas.append("sem topo à esquerda para medir o espaço")
    elif espaco is not None and espaco < p.espaco_min:
        recusas.append("sem espaço gráfico (trava a %.1fR)" % espaco)
    tend = bool(t >= 20 and np.isfinite(cx.m200[t]) and cx.m200[t] > cx.m200[t - 20])
    vol_x = float(cx.v[t] / max(1.0, np.nanmean(cx.v[t - 20:t])))
    s = {
        "date": cx.df.index[t], "t": t, "setup": setup, "direcao": "compra",
        "entrada": entrada, "stop": stop, "risco_por_acao": risco, "nivel": float(nivel),
        "fundo_estrutura": float(fundo_estrutura), "obstaculo": obst, "espaco_r": espaco,
        "alvo_figura": alvo_figura,
        "classe_trade": "descartar" if recusas else "A",
        "observacoes": "; ".join(recusas + obs),
        "f_tendencia": float(tend), "f_rompe_atr": float(rompe_atr), "f_risco_atr": float(risco / a14) if np.isfinite(risco) else np.nan,
        "f_risco_pct": float(risco / entrada) if np.isfinite(risco) else np.nan, "f_vol_x": vol_x,
        "f_obv20": float(cx.obv[t] > np.nanmax(cx.obv[t - 20:t])),
        "f_acima_200": float(entrada > cx.m200[t]) if np.isfinite(cx.m200[t]) else np.nan,
        "f_earnings": float(earn), "f_seguidos": float(seg),
    }
    if extra:
        s.update(extra)
    return s


def simular(df: pd.DataFrame, t: int, entrada: float, stop: float, alvo: float | None, modo: str,
            custo: float = 0.0005, horizonte: int = 60, ema5=None, gatilho_protege: float | None = None,
            entrada_intradia: bool = False) -> dict:
    """Saídas do Rudá (compra), em R do risco de pânico:
      'alvo'   : alvo fixo (topo anterior ou projeção da figura) ou stop
      'protege': no alvo protege no 0x0 e conduz pelo fechamento abaixo da EMA5 (A25 3:20; A08 34:24)
    Gap além do stop sai na abertura. R cortado entre -3 e +10 (robustez)."""
    risco = entrada - stop
    gat = gatilho_protege if gatilho_protege is not None else alvo
    if not risco > 0 or (modo == "alvo" and (alvo is None or not alvo > entrada)) or (modo != "alvo" and gat is None):
        return {"r": np.nan, "tipo": "sem_alvo", "dias": 0}
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    if entrada_intradia and l[t] <= stop:          # entrou por ordem e o mesmo candle bateu o stop (conservador)
        r = -1.0 - 2 * entrada * custo / risco
        return {"r": float(r), "tipo": "stop_mesmo_dia", "dias": 0}
    if ema5 is None:
        ema5 = df["close"].ewm(span=5, adjust=False).mean().to_numpy()
    st, conduz = stop, False
    fim = min(len(df) - 1, t + horizonte)
    saida, tipo, dias = None, "tempo", 0
    for i in range(t + 1, fim + 1):
        dias = i - t
        if o[i] <= st:
            saida, tipo = o[i], "stop_gap"; break
        if l[i] <= st:
            saida, tipo = st, ("stop" if st == stop else "stop_protegido"); break
        if modo == "alvo":
            if o[i] >= alvo:
                saida, tipo = o[i], "alvo"; break
            if h[i] >= alvo:
                saida, tipo = alvo, "alvo"; break
        else:
            if not conduz and h[i] >= gat:
                conduz, st = True, max(st, entrada)
            if conduz and c[i] < ema5[i]:
                saida, tipo = c[i], "ema5"; break
    if saida is None:
        saida = c[fim]
    r = (saida - entrada) / risco - (entrada + saida) * custo / risco
    return {"r": float(np.clip(r, -3, 10)), "tipo": tipo, "dias": int(dias)}
