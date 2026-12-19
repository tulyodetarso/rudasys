"""Rompendo agora: rodada de pré-fechamento (~15h20 de NY), com o pregão aberto (19/12/2026).

Parte das figuras que estavam ARMANDO no fechamento de ontem (o mesmo `radar`, a lista da noite) e confere o
preço de agora contra o nível de cada uma:
  - rompendo: preço acima do nível (a LTB é projetada um candle à frente);
  - quase:    ainda abaixo, a até 0,5% do nível [I: número nosso, não do Rudá].
Não é sinal de entrada: o Rudá entra em ação no fechamento, ~5 minutos antes (regras 5.1 e 5.2), sem antecipar (5.11).

OBV, em três estados:
  - "antes": rompeu a máxima de 20 dias ANTES do preço, em algum dos 5 pregões anteriores (advanced breakout);
  - "junto": está rompendo só hoje, com volume do dia ainda incompleto;
  - "não":   sem confirmação.
O candle de hoje é parcial: volume, OBV e formato do candle ainda mudam até as 16h de NY.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from rudasys.radar import radar

QUASE_PCT = 0.5
JANELA_OBV = 5


def _nivel_hoje(df: pd.DataFrame, x: dict) -> float:
    """Nível no candle de hoje. Caixa e triângulo são horizontais; a LTB anda um candle."""
    if x["figura"] != "LTB":
        return float(x["nivel"])
    p = x["geo"]["linha"]
    a, b = (df.index.get_loc(pd.Timestamp(q["data"])) for q in (p[0], p[1]))
    m = (p[1]["preco"] - p[0]["preco"]) / (b - a)
    return float(p[0]["preco"] + m * (len(df) - 1 - a))


def estado_obv(c: np.ndarray, v: np.ndarray) -> str:
    obv = np.cumsum(np.sign(np.r_[0, np.diff(c)]) * v)
    t = len(c) - 1
    for k in range(t - JANELA_OBV, t):
        if obv[k] > obv[k - 20:k].max() and c[k] <= c[k - 20:k].max():
            return "antes"
    return "junto" if obv[t] > obv[t - 20:t].max() else "não"


def agora(df: pd.DataFrame) -> dict | None:
    """`df` é o diário com o candle PARCIAL de hoje na última linha. Uma linha por ativo, ou None."""
    df = df[["open", "high", "low", "close", "volume"]].dropna()
    if len(df) < 221:
        return None
    figuras = radar(df.iloc[:-1])
    if not figuras:
        return None
    o, h, l, c, v = (df[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    preco = float(c[-1])
    itens = []
    for x in figuras:
        n = _nivel_hoje(df, x)
        itens.append({"figura": x["figura"], "nivel": n, "dist_pct": (n - preco) / preco * 100,
                      "volume_secando": x["volume_secando"], "geo": x["geo"]})
    rompidos = [i for i in itens if i["dist_pct"] < 0]
    perto = [i for i in itens if 0 <= i["dist_pct"] <= QUASE_PCT]
    usados = rompidos or perto
    if not usados:
        return None
    ref = max(rompidos, key=lambda i: i["nivel"]) if rompidos else min(perto, key=lambda i: i["dist_pct"])
    mm200 = pd.Series(c).rolling(200).mean().to_numpy()
    mm50 = float(c[-50:].mean())
    rng = h[-1] - l[-1]
    cheio = bool(rng > 0 and abs(c[-1] - o[-1]) >= 0.5 * rng and c[-1] >= h[-1] - rng / 3)
    obv = estado_obv(c, v)
    selos = {"obv": obv != "não", "acima_mm200": bool(preco > mm200[-1]), "mm200_subindo": bool(mm200[-1] > mm200[-21]),
             "volume_secando": bool(any(i["volume_secando"] for i in usados))}
    return {"estado": "rompendo" if rompidos else "quase", "figura": " + ".join(dict.fromkeys(i["figura"] for i in usados)),
            "nivel": round(ref["nivel"], 2), "preco": round(preco, 2), "dist_pct": round(ref["dist_pct"], 2),
            "obv": obv, "selos": selos, "n_selos": sum(selos.values()),
            "geo": ref["geo"], "esticado": bool(preco / mm50 - 1 >= 0.10), "candle_cheio": cheio}


def ordenar(linhas: list[dict]) -> list[dict]:
    o = {"antes": 0, "junto": 1, "não": 2}
    return sorted(linhas, key=lambda x: (x["estado"] != "rompendo", o[x["obv"]], -x["n_selos"], abs(x["dist_pct"])))
