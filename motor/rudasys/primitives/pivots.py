"""Pivôs (topos e fundos) por ZigZag com limiar em ATR.

Um topo só é CONFIRMADO quando o preço recua `k` ATRs a partir dele (e vice-versa
para fundos). Guardamos as duas datas — a do pivô e a da confirmação — porque o
sistema só pode usar um pivô a partir do dia em que ele ficou visível.
Sem isso, o backtest "veria o futuro".
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..indicators import atr


def zigzag(df: pd.DataFrame, k: float = 2.0, n_atr: int = 14, por_corpo: bool = False,
           por_fechamento: bool = False) -> pd.DataFrame:
    """Devolve: date (do pivô), tipo ('topo'/'fundo'), preco, confirmado_em.

    por_corpo=True usa máximo/mínimo do CORPO (abertura/fechamento) em vez dos pavios —
    é como o Rudá traça a caixa nas aulas.
    por_fechamento=True usa só o FECHAMENTO (zigue-zague de fechamentos do regulamento, 3.0.7 / item 6).
    """
    if por_fechamento:
        alto = baixo = df["close"].to_numpy()
    elif por_corpo:
        alto = df[["open", "close"]].max(axis=1).to_numpy()
        baixo = df[["open", "close"]].min(axis=1).to_numpy()
    else:
        alto, baixo = df["high"].to_numpy(), df["low"].to_numpy()
    limiar = (atr(df, n_atr) * k).to_numpy()
    datas = df.index

    pivos: list[dict] = []
    direcao = 0               # 1 procurando topo, -1 procurando fundo, 0 indefinido
    i_ext = 0
    for i in range(len(df)):
        if np.isnan(limiar[i]):
            continue
        if direcao == 0:
            i_ext, direcao = i, 1
            continue
        if direcao == 1:
            if alto[i] >= alto[i_ext]:
                i_ext = i
            elif alto[i_ext] - baixo[i] >= limiar[i]:
                pivos.append({"date": datas[i_ext], "tipo": "topo", "preco": alto[i_ext], "confirmado_em": datas[i]})
                direcao, i_ext = -1, i
        else:
            if baixo[i] <= baixo[i_ext]:
                i_ext = i
            elif alto[i] - baixo[i_ext] >= limiar[i]:
                pivos.append({"date": datas[i_ext], "tipo": "fundo", "preco": baixo[i_ext], "confirmado_em": datas[i]})
                direcao, i_ext = 1, i
    return pd.DataFrame(pivos, columns=["date", "tipo", "preco", "confirmado_em"])


def visiveis_em(pivos: pd.DataFrame, dia: pd.Timestamp) -> pd.DataFrame:
    """Só os pivôs que já estavam confirmados no fechamento de `dia`."""
    return pivos[pivos["confirmado_em"] <= dia]
