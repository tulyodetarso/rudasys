"""Backtest fiel do caixote e o rótulo do Modelo Resultado (triple barrier em R).

Regras de saída (aulas / apostila do Rudá):
  - stop técnico (do sinal). Se o dia abre abaixo do stop (gap), sai na abertura.
  - alvo = projeção de 100% da altura da caixa a partir do topo (alvo 100%).
  - invalidação: fechamento de volta dentro da congestão -> saída no fechamento.
  - limite de tempo (horizonte) -> sai no fechamento do último dia.
Se stop e alvo cabem no mesmo candle, conta stop (conservador).
Custos: % por lado sobre o preço (spread/comissão), descontado do resultado em R.

Entrada: fechamento do dia do rompimento (aproxima a entrada das 15:55 de NY).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ParamsSaida:
    horizonte: int = 60          # candles
    alvo_mult: float = 1.0       # 100% da altura da caixa
    invalidacao: bool = True
    custo_pct: float = 0.0005    # por lado (ações ~0,05%; ajustar por classe)


def resultado(df: pd.DataFrame, t: int, entrada: float, stop: float, topo: float, fundo: float,
              p: ParamsSaida = ParamsSaida()) -> dict:
    risco = entrada - stop
    if not (risco > 0):
        return {"tipo_saida": "sem_risco", "r": np.nan}
    alvo = topo + (topo - fundo) * p.alvo_mult
    if alvo <= entrada:
        # o próprio candle de rompimento já passou do alvo de 100%: rompimento esticado, o Rudá não entra
        return {"tipo_saida": "esticado_alem_do_alvo", "r": np.nan, "alvo": float(alvo)}
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    mfe = mae = 0.0
    saida, tipo, dias = None, "tempo", 0
    fim = min(len(df) - 1, t + p.horizonte)
    for i in range(t + 1, fim + 1):
        dias = i - t
        if o[i] <= stop:
            saida, tipo = o[i], "stop_gap"
        elif l[i] <= stop:
            saida, tipo = stop, "stop"
        elif o[i] >= alvo:
            saida, tipo = o[i], "alvo"
        elif h[i] >= alvo:
            saida, tipo = alvo, "alvo"
        mfe = max(mfe, (min(h[i], alvo) - entrada) / risco)
        mae = min(mae, (max(l[i], stop) - entrada) / risco)
        if saida is not None:
            break
        if p.invalidacao and c[i] < topo:
            saida, tipo = c[i], "invalidou"
            break
    if saida is None:
        if fim <= t:
            return {"tipo_saida": "sem_futuro", "r": np.nan}
        saida = c[fim]
        if fim < t + p.horizonte:
            tipo = "em_aberto"   # o histórico acabou antes do horizonte
    r_bruto = (saida - entrada) / risco
    custo_r = (entrada + saida) * p.custo_pct / risco
    return {"tipo_saida": tipo, "saida": float(saida), "dias": dias, "alvo": float(alvo),
            "r_bruto": float(r_bruto), "r": float(r_bruto - custo_r), "mfe_r": float(mfe), "mae_r": float(mae)}


def resumo(trades: pd.DataFrame, por: str | list[str] = "classe_trade") -> pd.DataFrame:
    """Expectativa, acerto, payoff e fator de lucro por grupo (só trades fechados)."""
    t = trades[trades["r"].notna() & (trades["tipo_saida"] != "em_aberto")]

    def stats(g: pd.DataFrame) -> pd.Series:
        r = g["r"]
        ganhos, perdas = r[r > 0], r[r <= 0]
        return pd.Series({
            "trades": len(r), "acerto": (r > 0).mean(), "expectativa_r": r.mean(),
            "mediana_r": r.median(), "payoff": ganhos.mean() / -perdas.mean() if len(perdas) and perdas.mean() < 0 else np.nan,
            "fator_lucro": ganhos.sum() / -perdas.sum() if perdas.sum() < 0 else np.nan,
            "pior_r": r.min(), "melhor_r": r.max(), "dias_medio": g["dias"].mean(),
        })
    return t.groupby(por).apply(stats, include_groups=False)


def monte_carlo(r: np.ndarray, risco_pct: float, trades_por_ano: int, anos: int = 1,
                caminhos: int = 5000, semente: int = 7) -> dict:
    """Sorteia sequências de trades (com reposição) e mede retorno e pior queda (drawdown).
    Serve para DIMENSIONAR o risco: com essa expectativa e esse % por trade, quão fundo
    a conta pode cair num ano ruim?"""
    r = np.asarray(r, dtype=float)
    r = r[np.isfinite(r)]
    if r.size < 20:
        return {}
    rng = np.random.default_rng(semente)
    n = trades_por_ano * anos
    amostra = rng.choice(r, size=(caminhos, n), replace=True)
    curva = np.cumprod(1 + amostra * risco_pct, axis=1)
    pico = np.maximum.accumulate(np.concatenate([np.ones((caminhos, 1)), curva], axis=1), axis=1)[:, 1:]
    dd = (curva / pico - 1).min(axis=1)
    ret = curva[:, -1] - 1
    # pior sequência de perdas seguidas
    perdas = amostra <= 0
    seq = np.zeros(caminhos, dtype=int)
    atual = np.zeros(caminhos, dtype=int)
    for j in range(n):
        atual = np.where(perdas[:, j], atual + 1, 0)
        seq = np.maximum(seq, atual)
    q = lambda x, p: float(np.percentile(x, p))  # noqa: E731
    return {"risco_pct": risco_pct, "trades_por_ano": trades_por_ano,
            "retorno_mediano": q(ret, 50), "retorno_p5": q(ret, 5), "retorno_p95": q(ret, 95),
            "dd_mediano": q(dd, 50), "dd_p95": q(dd, 5), "prob_perder_ano": float((ret < 0).mean()),
            "seq_perdas_p95": q(seq, 95)}
