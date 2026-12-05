"""Checagens de qualidade. Dado ruim vira caixote falso — então barramos antes.

Cada checagem devolve uma lista de problemas (data, tipo, detalhe). Nada é
"consertado" em silêncio: o relatório mostra, e quem decide é você.
"""
from __future__ import annotations

import pandas as pd

from .base import Classe


def checar(df: pd.DataFrame, classe: Classe, salto_suspeito: float = 0.45) -> pd.DataFrame:
    problemas: list[dict] = []

    def add(datas, tipo, detalhe=""):
        for d in datas:
            problemas.append({"date": d, "tipo": tipo, "detalhe": detalhe})

    if df.empty:
        return pd.DataFrame([{"date": None, "tipo": "vazio", "detalhe": "sem candles"}])

    o, h, l, c = df["open"], df["high"], df["low"], df["close"]
    add(df.index[df[["open", "high", "low", "close"]].isna().any(axis=1)], "preco_faltando")
    add(df.index[(df[["open", "high", "low", "close"]] <= 0).any(axis=1)], "preco_nao_positivo")
    add(df.index[(h < pd.concat([o, c], axis=1).max(axis=1)) | (l > pd.concat([o, c], axis=1).min(axis=1))],
        "ohlc_incoerente", "máxima/mínima não contém abertura/fechamento")

    # salto grande de um fechamento para o seguinte = possível split não ajustado ou erro
    ret = c.pct_change().abs()
    add(ret.index[ret > salto_suspeito], "salto_suspeito", f"> {salto_suspeito:.0%} num dia")

    if classe.usa_volume:
        v = df["volume"]
        add(df.index[v.isna()], "volume_faltando", "OBV depende disso")
        add(df.index[v < 0], "volume_negativo")
        zeros = v.eq(0)
        if zeros.mean() > 0.02:
            add([df.index[-1]], "muitos_volumes_zero", f"{zeros.mean():.1%} dos dias")

    # buracos: mais de 7 dias corridos sem candle (fim de semana + feriado não passa disso)
    dias_uteis = pd.Series(df.index).diff().dt.days
    buracos = df.index[1:][dias_uteis.iloc[1:].to_numpy() > 7]
    add(buracos, "buraco", "mais de 7 dias corridos sem candle")

    return pd.DataFrame(problemas, columns=["date", "tipo", "detalhe"])
