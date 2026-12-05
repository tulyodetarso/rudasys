"""Contrato comum das fontes de dados.

Toda fonte (Yahoo, Massive, MT5...) devolve candles no MESMO formato, para que
o resto do sistema nunca saiba de onde o dado veio. Trocar de fonte = trocar o
adaptador, sem mexer em indicadores, detector ou backtest.

Formato padrão (DataFrame):
    índice:  DatetimeIndex chamado "date" (data do pregão, sem fuso; candle diário)
    colunas: open, high, low, close (float64), volume (float64)
Preços ajustados por desdobramento (split), NÃO por dividendo — é o que o
TradingView mostra por padrão e o que o Rudá vê nas aulas.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from enum import Enum

import pandas as pd

COLUNAS = ["open", "high", "low", "close", "volume"]


class Classe(str, Enum):
    ACAO = "acao"            # ação ou ETF americano — volume REAL da bolsa
    FOREX = "forex"          # sem volume confiável (Rudá não usa OBV)
    COMMODITY = "commodity"  # ouro, prata, WTI, gás... sem OBV
    INDICE = "indice"
    CRIPTO = "cripto"

    @property
    def usa_volume(self) -> bool:
        """Regra do Rudá: OBV/volume só em ações, do diário para cima."""
        return self is Classe.ACAO


@dataclass(frozen=True)
class Ativo:
    simbolo: str            # símbolo canônico do sistema (ex.: "AAPL", "EURUSD", "XAUUSD")
    classe: Classe
    simbolo_fonte: str | None = None  # como a fonte chama (ex.: "GC=F" no Yahoo)

    @property
    def na_fonte(self) -> str:
        return self.simbolo_fonte or self.simbolo


class FonteDeDados(ABC):
    nome: str = "base"

    @abstractmethod
    def historico_diario(self, ativo: Ativo, inicio: date, fim: date) -> pd.DataFrame:
        """Candles diários de `inicio` a `fim` (inclusive) no formato padrão."""

    def suporta(self, ativo: Ativo) -> bool:  # pragma: no cover - sobrescrito
        return True


def padronizar(df: pd.DataFrame) -> pd.DataFrame:
    """Garante o formato padrão: colunas, tipos, índice ordenado e sem duplicatas."""
    faltando = [c for c in COLUNAS if c not in df.columns]
    if faltando:
        raise ValueError(f"colunas ausentes: {faltando}")
    out = df[COLUNAS].astype("float64").copy()
    idx = pd.to_datetime(out.index)
    if getattr(idx, "tz", None) is not None:
        idx = idx.tz_localize(None)
    out.index = idx.normalize()
    out.index.name = "date"
    out = out[~out.index.duplicated(keep="last")].sort_index()
    return out
