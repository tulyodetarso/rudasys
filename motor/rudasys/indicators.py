"""Indicadores do método, com as convenções do TradingView (o que o Rudá vê).

Médias da tabela do Guia: EMA 5/10/20/400 e SMA 50/200/250.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def rma(s: pd.Series, n: int) -> pd.Series:
    """Média de Wilder (usada no IFR e no ATR do TradingView)."""
    return s.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()


def ifr(close: pd.Series, n: int = 14) -> pd.Series:
    """IFR (RSI) de Wilder."""
    d = close.diff()
    ganho = rma(d.clip(lower=0), n)
    perda = rma(-d.clip(upper=0), n)
    rs = ganho / perda
    out = 100 - 100 / (1 + rs)
    return out.where(perda != 0, 100.0)


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    pc = df["close"].shift()
    tr = pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1).max(axis=1)
    return rma(tr, n)


def obv(df: pd.DataFrame) -> pd.Series:
    """OBV clássico: soma o volume nos dias de alta, subtrai nos de baixa.
    Só tem significado com volume REAL de bolsa (ações). Em forex/commodities devolve NaN."""
    if df["volume"].isna().all():
        return pd.Series(np.nan, index=df.index, name="obv")
    sinal = np.sign(df["close"].diff()).fillna(0)
    return (sinal * df["volume"].fillna(0)).cumsum().rename("obv")


def adicionar_padrao(df: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta ao DataFrame as colunas que o checklist do caixote usa."""
    out = df.copy()
    c = out["close"]
    for n in (5, 10, 20, 400):
        out[f"ema{n}"] = ema(c, n)
    for n in (50, 200, 250):
        out[f"sma{n}"] = sma(c, n)
    out["ifr14"] = ifr(c, 14)
    out["atr14"] = atr(out, 14)
    out["obv"] = obv(out)
    out["obv_max20"] = out["obv"].rolling(20, min_periods=20).max()
    out["vol_media20"] = out["volume"].rolling(20, min_periods=20).mean()
    return out
