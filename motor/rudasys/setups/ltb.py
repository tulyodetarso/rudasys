"""Setup: rompimento de LTB (linha de tendência de baixa), regras das aulas do Rudá.

  - LT se traça por máximas (padrão); começa num topo e passa por um topo mais baixo (Aula 08, min 229–251)
  - rompimento é por FECHAMENTO acima da linha; furou e fechou dentro = a LT só é reajustada
  - "linha de tendência se opera sempre, única e exclusivamente com estrutura" (min 260):
    zigue-zague com fundo mais alto antes do rompimento; sem estrutura o stop fica enorme (ex. 23%) -> descarta
  - boa LT tem média embaixo; a média de 50 "sempre apoia o rompimento" dos que vão (min 284–288)
  - trades só de linha, sem estrutura clara, são trade B / risco (Aula 28)
  - stop: o mais curto entre o fundo da estrutura (o fundo mais alto) e a mínima do candle; com gap,
    abaixo do gap; nunca a menos de 0,25 ATR (premissa de ruído)
Sem olhar o futuro: só usa pivôs já confirmados até a véspera.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..indicators import adicionar_padrao
from ..primitives.pivots import zigzag


@dataclass(frozen=True)
class ParamsLTB:
    k_pivo_atr: float = 1.5          # calibrado (7/9 exemplos): tamanho mínimo do swing que vira topo (traça a LT)
    k_fundo_atr: float = 1.5         # calibrado: zigue-zague mais fino para enxergar o fundo mais alto
    duracao_min: int = 15            # candles entre o 1º topo e o rompimento
    duracao_max: int = 250
    toque_tol_atr: float = 0.5       # topos a até 0,5 ATR da linha contam como toque
    stop_max_pct: float = 0.12       # calibrado: stop mais largo que isso = sem estrutura útil (o Rudá cita 23% como absurdo)
    risco_min_atr: float = 0.25
    esticado_atr: float = 1.5        # fechou longe demais da linha = esperar pullback
    volume_x_media: float = 1.3


def _linha(i1, p1, i2, p2):
    a = (p2 - p1) / (i2 - i1)
    return lambda i: p1 + a * (i - i1)


def varrer_ltb(df_bruto: pd.DataFrame, usa_volume: bool = True, p: ParamsLTB = ParamsLTB(),
               desde: pd.Timestamp | None = None) -> pd.DataFrame:
    df = adicionar_padrao(df_bruto)
    n = len(df)
    pos = {d: i for i, d in enumerate(df.index)}
    zz = zigzag(df, k=p.k_pivo_atr)
    tp = zz[zz["tipo"] == "topo"]
    zf = zigzag(df, k=p.k_fundo_atr)
    fd = zf[zf["tipo"] == "fundo"]
    t_i = np.array([pos[d] for d in tp["date"]]); t_c = np.array([pos[d] for d in tp["confirmado_em"]]); t_p = tp["preco"].to_numpy(float)
    f_i = np.array([pos[d] for d in fd["date"]]); f_c = np.array([pos[d] for d in fd["confirmado_em"]]); f_p = fd["preco"].to_numpy(float)
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    v = df["volume"].to_numpy()
    atr = df["atr14"].to_numpy()
    sinais = []
    for t in range(60, n):
        if desde is not None and df.index[t] < desde:
            continue
        a14 = atr[t - 1]
        if not np.isfinite(a14):
            continue
        vis = (t_c < t) & (t_i >= t - p.duracao_max)
        if vis.sum() < 2:
            continue
        ii, pp = t_i[vis], t_p[vis]
        melhor = None
        # i2 = topo mais recente; i1 = topo anterior MAIS ALTO; escolhe a linha mais longa ainda intacta
        i2, p2 = ii[-1], pp[-1]
        for j in range(len(ii) - 2, -1, -1):
            i1, p1 = ii[j], pp[j]
            if p1 <= p2 or t - i1 < p.duracao_min:
                continue
            L = _linha(i1, p1, i2, p2)
            idx = np.arange(i1 + 1, t)
            if np.any(c[idx] > L(idx)):          # já tinha fechado acima antes: linha não vale
                continue
            if c[t] > L(t) and c[t - 1] <= L(t - 1):
                toques = int(np.sum(np.abs(pp[j:] - L(ii[j:])) <= p.toque_tol_atr * a14))
                melhor = (i1, p1, L, toques)
        if melhor is None:
            continue
        i1, p1, L, toques = melhor
        nivel = float(L(t))
        # estrutura: o último fundo confirmado depois do 2º topo é mais alto que o fundo anterior
        fv = f_c < t
        fi, fp_ = f_i[fv], f_p[fv]
        estrutura, fundo_estr = False, np.nan
        if len(fp_) >= 2 and fi[-2] >= i1:
            estrutura = fp_[-1] > fp_[-2]
            fundo_estr = fp_[-1]
        entrada = float(c[t])
        stop = float(fundo_estr) if estrutura else float(min(l[t], l[t - 1]))
        stop = max(stop, float(min(l[t], l[t - 1]))) if estrutura else stop   # o mais curto que protege
        obs = []
        if o[t] > h[t - 1]:
            stop = min(stop, float(h[t - 1]))
            obs.append("rompeu com gap: stop abaixo do gap")
        stop = min(stop, entrada - p.risco_min_atr * a14)
        risco = entrada - stop
        row = df.iloc[t]
        mm50_ok = bool(np.isfinite(row["sma50"]) and row["sma50"] < entrada)
        esticado = (entrada - nivel) / a14 > p.esticado_atr
        if usa_volume:
            L_ = max(10, t - i1)
            cm = v[t - L_:t].mean()
            vol_ok = bool(v[t] > p.volume_x_media * cm or v[t - 3:t + 1].mean() > cm)
            obv = df["obv"]
            obv_ok = bool(obv.iat[t] >= obv.iloc[t - L_:t].max() or obv.iat[t] > obv.iloc[t - 20:t + 1].mean())
        else:
            vol_ok = obv_ok = True
        medias_ok = bool(row["close"] > max(row["ema5"], row["ema10"], row["ema20"]) and row["ema5"] > row["ema20"])
        stop_ok = risco / entrada <= p.stop_max_pct
        itens = {"estrutura": estrutura, "mm50": mm50_ok, "volume": vol_ok, "obv": obv_ok,
                 "medias": medias_ok, "stop_ok": stop_ok, "nao_esticado": not esticado}
        nota = sum(itens.values())
        if not estrutura or not stop_ok or esticado:
            classe = "descartar"
            if not estrutura:
                obs.append("LT sem estrutura (sem fundo mais alto): o Rudá não opera")
            if esticado:
                obs.append("rompimento esticado: esperar pullback")
        elif nota == 7:
            classe = "A"
        elif nota >= 5:
            classe = "B"
        else:
            classe = "descartar"
        sinais.append({
            "date": df.index[t], "setup": "ltb", "inicio_lt": df.index[i1], "candles_lt": int(t - i1),
            "toques": toques, "nivel_lt": nivel, "topo": nivel, "fundo": float(fundo_estr) if estrutura else float(stop),
            "entrada": entrada, "stop": stop, "risco_por_acao": risco, "nota": nota, "classe_trade": classe,
            "observacoes": "; ".join(obs),
            **{f"item_{k}": v for k, v in itens.items()},
            "f_candles_lt": float(t - i1), "f_toques": float(toques), "f_inclinacao_atr": float((p1 - L(i1 + 1)) / a14),
            "f_queda_pct": float(p1 / entrada - 1), "f_risco_pct": float(risco / entrada), "f_risco_atr": float(risco / a14),
            "f_rompe_atr": float((entrada - nivel) / a14), "f_dist_sma50_pct": float(entrada / row["sma50"] - 1),
            "f_dist_sma200_pct": float(entrada / row["sma200"] - 1), "f_ifr14": float(row["ifr14"]),
            "f_estrutura": float(estrutura), "f_mm50": float(mm50_ok), "f_atr_pct": float(a14 / entrada),
        })
    return pd.DataFrame(sinais)
