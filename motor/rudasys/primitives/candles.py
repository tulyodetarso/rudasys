"""Padrões de candle com os critérios que o Rudá deu nas aulas.

FIXOS (vêm das aulas, não se calibram):
  - Martelo: sombra inferior >= 2,5x o corpo (Aula 25, PDF da aluna aceito pelo Rudá)
  - Engolfo: o 2º candle engole o 1º INCLUSIVE o pavio (Aula 25)
  - Harami: 2º candle dentro do corpo do 1º, abrindo com gap (Aula 25)
  - Stop no marubozu: 50% do candle (Aula 25)
CALIBRÁVEIS (o Rudá não deu número; serão ajustados com os exemplos ouro):
  - o que é corpo "dominante" no marubozu
  - o que é candle de ignição "forte" (Aulas 04 e 26: sem número)
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ParamsCandle:
    martelo_sombra_x_corpo: float = 2.5     # FIXO (Aula 25)
    martelo_sombra_sup_max_x_corpo: float = 1.0  # calibrável: sombra de cima pequena
    marubozu_corpo_min: float = 0.85        # calibrável: corpo/amplitude
    ignicao_corpo_min: float = 0.60         # calibrável: corpo/amplitude
    ignicao_corpo_x_mediana: float = 1.8    # calibrável: corpo vs mediana dos últimos N
    ignicao_janela: int = 20


def anatomia(df: pd.DataFrame) -> pd.DataFrame:
    o, h, l, c = df["open"], df["high"], df["low"], df["close"]
    corpo = (c - o).abs()
    amplitude = (h - l).replace(0, float("nan"))
    return pd.DataFrame({
        "alta": c > o,
        "corpo": corpo,
        "amplitude": h - l,
        "corpo_rel": corpo / amplitude,
        "sombra_sup": h - pd.concat([o, c], axis=1).max(axis=1),
        "sombra_inf": pd.concat([o, c], axis=1).min(axis=1) - l,
        "fech_pos": (c - l) / amplitude,   # 1 = fechou na máxima, 0 = na mínima
    }, index=df.index)


def martelo(df: pd.DataFrame, p: ParamsCandle = ParamsCandle()) -> pd.Series:
    a = anatomia(df)
    corpo = a["corpo"].where(a["corpo"] > 0, a["amplitude"] * 0.01)  # doji: corpo mínimo
    return ((a["sombra_inf"] >= p.martelo_sombra_x_corpo * corpo)
            & (a["sombra_sup"] <= p.martelo_sombra_sup_max_x_corpo * corpo)).rename("martelo")


def engolfo_alta(df: pd.DataFrame) -> pd.Series:
    """Candle de alta que engole o anterior (de baixa) inteiro, incluindo pavios."""
    prev = df.shift()
    return ((df["close"] > df["open"]) & (prev["close"] < prev["open"])
            & (df["high"] >= prev["high"]) & (df["low"] <= prev["low"])).rename("engolfo_alta")


def engolfo_baixa(df: pd.DataFrame) -> pd.Series:
    prev = df.shift()
    return ((df["close"] < df["open"]) & (prev["close"] > prev["open"])
            & (df["high"] >= prev["high"]) & (df["low"] <= prev["low"])).rename("engolfo_baixa")


def harami(df: pd.DataFrame) -> pd.Series:
    """2º candle com corpo dentro do corpo do 1º e abertura em gap em relação ao fechamento do 1º."""
    prev = df.shift()
    topo_p = pd.concat([prev["open"], prev["close"]], axis=1).max(axis=1)
    fundo_p = pd.concat([prev["open"], prev["close"]], axis=1).min(axis=1)
    topo = pd.concat([df["open"], df["close"]], axis=1).max(axis=1)
    fundo = pd.concat([df["open"], df["close"]], axis=1).min(axis=1)
    dentro = (topo <= topo_p) & (fundo >= fundo_p) & ((topo - fundo) < (topo_p - fundo_p))
    gap = df["open"] != prev["close"]
    return (dentro & gap).rename("harami")


def marubozu(df: pd.DataFrame, p: ParamsCandle = ParamsCandle()) -> pd.Series:
    return (anatomia(df)["corpo_rel"] >= p.marubozu_corpo_min).rename("marubozu")


def stop_marubozu(df: pd.DataFrame) -> pd.Series:
    """Stop em 50% do candle (Aula 25)."""
    return ((df["high"] + df["low"]) / 2).rename("stop_50")


def ignicao(df: pd.DataFrame, p: ParamsCandle = ParamsCandle(), alta: bool = True) -> pd.Series:
    """Candle de ignição: corpo dominante, na direção certa e bem maior que o normal.
    Versão inicial — os limiares serão calibrados contra os exemplos ouro do Rudá."""
    a = anatomia(df)
    mediana = a["corpo"].rolling(p.ignicao_janela, min_periods=p.ignicao_janela).median().shift()
    direcao = a["alta"] if alta else ~a["alta"]
    return (direcao
            & (a["corpo_rel"] >= p.ignicao_corpo_min)
            & (a["corpo"] >= p.ignicao_corpo_x_mediana * mediana)).rename("ignicao")
